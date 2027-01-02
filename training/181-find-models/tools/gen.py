"""Generates every slide of "모델은 어디서 찾나요" (로컬 LLM 시작하기 2강) and slides/deck.json.

Story: a model page on Hugging Face looks good, but `ollama pull hf.co/Qwen/Qwen3-0.6B` stops with "Repository is not GGUF".
Part 1 shows that scene and where models live. Part 2 reads the long name of 1강 piece by piece, then the three file
formats. Part 3 pulls and runs a GGUF repository. Part 4 reads the model card, ollama show and the license. Part 5 is
real errors and the small-model trap (the word 라떼 read as the English "late"). Part 6 is three real jobs.

Terminal lines are real: tools/gen_responses.py, Ollama 0.40.25 on an M1 Max, 2026-12-23. File sizes, license names and
the gated flag come from the public Hugging Face API on the same day.

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide; words sit on the object as tags; the
slide keeps one caption line and the notes explain. Colors: who made it teal, size orange, purpose blue, compression
purple, errors red, done green. Highlights come from tools/HIGHLIGHT.md. No typing effect.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "모델은 어디서 찾나요", subject="로컬 LLM 시작하기", n=2, created="2026-12-23T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
WHO, SIZE, USE, ZIP, ERR, OK = TEAL, OR, BL, PUR, RED, GR
M = "qwen3:4b-instruct-2507-q4_K_M"
HF8 = "hf.co/Qwen/Qwen3-0.6B-GGUF:Q8_0"


def term(sid, rows, y=200, fs=30, title="터미널", lh=1.7, x=96, w=1728):
    return Term(x, y, w, rows, fs=fit_fs(rows, w, fs), title=title, sid=sid, lh=lh)


def outs(text):
    return [("out", l) for l in text.split("\n")]


def rich(*parts):
    """[(text, color)] on one mono line."""
    return "".join(f'<span style="color:{c}">{e(t)}</span>' for t, c in parts)


# ===== cover
art = [p(f"position:absolute;left:1090px;top:300px;width:700px;box-sizing:border-box;padding:26px 30px;border-radius:16px;background:#252C3A;border:4px solid #5FD3D9;font-family:{MONO};font-size:34px;font-weight:700;line-height:1.7;color:#DCE6FF;white-space:pre",
         rich(("qwen3", LT[TEAL]), (":", "#B8BEC9"), ("4b", LT[OR]), ("-", "#B8BEC9"), ("instruct", LT[BL]), ("\n-2507", "#B8BEC9"), ("-", "#B8BEC9"), ("q4_K_M", LT[PUR])), rise(1))]
for k, (t_, c) in enumerate((("이름", TEAL), ("크기", OR), ("용도", BL), ("압축", PUR))):
    art.append(p(f"position:absolute;left:{1090 + k * 180}px;top:480px;width:160px;text-align:center;font-size:32px;font-weight:700;color:{LT[c]}", t_, rise(2) + DELAY(k * 90)))
d.cover(["모델은", "어디서 찾나요"], ["긴 모델 이름을 읽고", "업무에 쓸 수 있는 모델을 골라요"], art,
        "1강에서 복사해서 쓴 긴 모델 이름을 오늘은 직접 읽어요. 이름에는 크기, 용도, 버전, 압축 방식이 들어 있어요. 이름을 읽을 줄 알면 수많은 모델 가운데 필요한 것을 직접 골라 받을 수 있어요. Hugging Face에서 찾은 모델을 Ollama로 실행해 보고, 회사 업무에 써도 되는지 라이선스도 읽어 봐요.")

# ===== part 1
o = d.page("stuck", "1. 들어가기", "Hugging Face에서 본 이름으로는 받지 못했어요")
t = term("stuck", [("cmd", "ollama pull hf.co/Qwen/Qwen3-0.6B"), ("err", O("181-07"))], fs=34, lh=1.9)
o += [t.html(), t.under(1, 0, "Qwen/Qwen3-0.6B", WHO), t.mark(2, 1, "Repository is not GGUF", ERR)]
y = 200 + t.h + 60
o.append(caption(y, "저장소는 있지만, Ollama가 읽을 수 있는 파일이 그 안에 없다는 뜻이에요.", 3, size=34))
o.append(caption(y + 70, "같은 모델을 GGUF 형식으로 올린 저장소가 따로 있어요. 3파트에서 받아요.", 4, color=WHO, size=34))
d.save("stuck", o, "Hugging Face는 모델을 올리고 내려받는 사이트예요. 여기에서 Qwen 팀이 만든 작은 모델 Qwen3 0.6B를 찾아, 1강에서 배운 ollama pull 뒤에 이름을 그대로 적었어요. 그랬더니 저장소가 GGUF가 아니거나 llama.cpp와 맞지 않는다는 오류가 나왔어요. llama.cpp는 Ollama가 안에서 모델을 실행할 때 쓰는 프로그램이고, GGUF는 이 프로그램이 읽는 파일 형식이에요. 모델은 있는데 파일 형식이 맞지 않는 거예요. 같은 모델을 GGUF로 올린 저장소를 찾으면 되는데, 그러려면 이름과 형식을 읽을 줄 알아야 해요. 오늘 화면의 터미널 출력은 2026년 12월 23일에 Ollama 0.40.25로 실제로 받은 결과예요.", part=("p1", "들어가기"))

o = d.page("map", "1. 들어가기", "원본 모델은 대부분 Hugging Face에 있어요")
o.append(nbox(96, 380, 520, 260, "Hugging Face", SIZE, "만든 팀의 원본, 다른 사람의 변환본", order=1, fs=42, mono=False))
SP = [("Ollama", "Ollama 라이브러리나 hf.co 이름으로 받아요", WHO), ("LM Studio", "앱에서 검색해서 받아요", SLATE), ("Docker Model Runner", "docker model pull로 받아요", SLATE)]
for k, (h_, s_, c) in enumerate(SP):
    y = 220 + k * 220
    o.append(nbox(1100, y, 724, 160, h_, c, s_, order=2, fs=36, mono=False, attrs=DELAY(k * 100)))
    o.append(arrow(632, 510, 1084, y + 80, c, 2, 5, 18))
o.append(p(f"position:absolute;left:96px;top:660px;width:520px;text-align:center;font-size:28px;font-weight:700;color:{SIZE}", "모델 카드와 라이선스도 여기에 있어요", fade(1)))
o.append(caption(890, "오늘은 Hugging Face에서 찾아 Ollama로 실행해요. 다른 도구는 4강에서 비교해요.", 3))
d.save("map", o, "Hugging Face에는 모델을 만든 팀이 올린 원본과, 다른 사람이 형식을 바꿔 올린 변환본이 함께 있어요. 오른쪽은 모델을 받아서 실행하는 도구예요. Ollama에서는 두 가지 방법으로 받아요. 바로 실행되는 모델을 모아 둔 Ollama 라이브러리에서 받거나, Hugging Face의 저장소 이름을 적어서 받아요. 1강에서 쓴 이름은 라이브러리의 이름이에요. LM Studio는 앱에서 검색해 받고, Docker Model Runner는 docker model pull 명령으로 받아요. 어느 도구로 받든 누가 만들었는지, 라이선스가 무엇인지는 보통 Hugging Face의 모델 카드에서 확인해요. 모든 모델이 Hugging Face에 있지는 않아요.")

o = d.page("order", "1. 들어가기", "모델을 받기 전에 확인할 네 가지")
ST = [("이름", "크기와 용도가 내 업무에 맞나요", USE), ("형식", "GGUF 파일이 있나요", ZIP), ("모델 카드", "원본, 언어, 기능이 적혀 있나요", WHO), ("라이선스", "이 업무에 써도 되나요", ERR)]
for k, (a_, b_, c) in enumerate(ST):
    y = 210 + k * 176
    o.append(f'<div{rise(k + 1)}>' + badge(96, y + 24, k + 1, c, None, 84) + p(f"position:absolute;left:230px;top:{y + 20}px;width:380px;font-size:52px;font-weight:700;color:{c};white-space:nowrap", a_)
             + p(f"position:absolute;left:640px;top:{y + 34}px;font-size:38px;color:{INK};white-space:nowrap", b_) + '</div>')
d.save("order", o, "모델을 받기 전에 이름, 형식, 모델 카드, 라이선스를 차례로 확인해요. 이름에서는 크기와 용도를, 파일 목록에서는 형식을 봐요. 모델 카드는 올린 사람이 저장소 첫 화면에 적는 소개 글이에요. 원본이 무엇인지, 어떤 언어를 지원하는지, 사진도 입력할 수 있는지 읽어요. 마지막으로 라이선스를 읽고 내 업무에 써도 되는지 확인해요. 내려받을 수 있다고 해서 업무에 써도 되는 것은 아니에요. 큰 모델은 받는 데 몇십 분이 걸리기도 하니 받기 전에 확인하는 편이 빨라요. 오늘 수업도 이 순서로 진행해요.")

# ===== part 2
o = d.page("pieces", "2. 이름과 형식 읽기", "모델 이름을 다섯 부분으로 나눠 읽기")
FS = 62
seg = [("qwen3", WHO, "모델 이름", "Qwen 팀의 3세대"), (":", GRAY, None, None), ("4b", SIZE, "크기", "파라미터 약 40억 개"), ("-", GRAY, None, None), ("instruct", USE, "용도", "지시를 따르도록 학습"), ("-", GRAY, None, None),
       ("2507", SLATE, "버전", "2025년 7월"), ("-", GRAY, None, None), ("q4_K_M", ZIP, "압축", "숫자 하나를 약 4비트로")]
x = 96 + (1728 - tw(M, FS)) / 2
labs = []
for k, (t_, c, h_, s_) in enumerate(seg):
    w = tw(t_, FS)
    o.append(p(f"position:absolute;left:{x:.0f}px;top:240px;font-family:{MONO};font-size:{FS}px;font-weight:700;color:{c};white-space:pre", e(t_)))
    if h_:
        labs.append((x + w / 2, c, h_, s_))
    x += w
for k, (cx, c, h_, s_) in enumerate(labs):
    bx = 96 + k * 352
    o.append(arrow(cx, 340, bx + 160, 470, c, k + 1, 4, 14))
    o.append(nbox(bx, 485, 320, 190, h_, c, s_, order=k + 1, fs=36, mono=False))
o.append(caption(760, "b는 10억(billion)이에요. 모델 안에 저장된 숫자를 파라미터라고 하고, 4b는 그 개수예요.", 6))
o.append(why("이름만 읽어도 받기 전에 파일 크기와 용도를 짐작할 수 있어요", 6))
d.save("pieces", o, "1강에서 쓴 모델 이름은 다섯 부분으로 나눠서 읽어요. 콜론 앞의 qwen3이 모델 이름이고, 그 뒤에 크기, 용도, 버전, 압축이 차례로 나와요. 모델 파일에는 숫자가 아주 많이 들어 있는데, 이 숫자를 파라미터라고 불러요. b가 10억이니 4b는 약 40억 개예요. instruct가 있으면 사람의 지시를 따르도록 더 학습한 모델이고, 2507은 2025년 7월에 나온 버전이에요. 맨 뒤의 q4_K_M을 보면 숫자 하나를 약 4비트로 줄여 저장했다는 것을 알 수 있어요. 이렇게 줄이는 방법을 양자화라고 해요. 이름을 짓는 방법은 모델마다 조금씩 달라서, 모르는 표기가 나오면 모델 카드에서 확인하세요.", part=("p2", "이름과 형식 읽기"))

o = d.page("words", "2. 이름과 형식 읽기", "모델 이름에 자주 나오는 표기")
W_ = [["0.6B, 4B, 32B", "파라미터 개수. 많을수록 메모리를 많이 써요", "메모리는 3강에서 계산해요"], ["30B-A3B", "30B 가운데 한 번에 3B만 골라 계산해요", "3강에서 다뤄요"], ["base", "글을 이어 쓰는 것만 학습한 모델", "질문에 답하지 않을 때가 있어요"],
      ["instruct, it, chat", "사람의 지시를 따르도록 더 학습한 모델", "처음 쓸 모델은 여기서 골라요"], ["thinking", "답하기 전에 추론 과정을 길게 쓰는 모델", "답이 늦게 나와요"], ["Q4_K_M, Q8_0", "숫자 하나를 약 4비트나 8비트로 저장", "Q8_0 파일이 더 커요"]]
o.append(table(96, 196, 1728, [("표기", 460), ("뜻", 748), ("알아 둘 것", 520)], W_, fs=32, rowh=112, attrs=STAGGER(1, 80), colors={(r, 0): c for r, c in enumerate((SIZE, SIZE, USE, USE, USE, ZIP))}, mono_cols=(0,)))
d.save("words", o, "다른 모델의 이름에도 자주 나오는 표기를 모았어요. B 앞의 숫자는 파라미터 개수예요. 30B-A3B처럼 A가 붙은 모델은 파라미터 300억 개를 저장해 두고, 계산할 때는 한 번에 30억 개만 골라 써요. 메모리를 계산할 때 어느 숫자를 쓰는지는 3강에서 배워요. base는 글을 이어 쓰는 것만 학습해서, 질문을 하면 답하지 않고 질문을 이어 쓸 수도 있어요. 그래서 처음에는 instruct나 it, chat이 붙은 모델을 골라요. thinking이 붙은 모델은 답을 찾아가는 과정을 먼저 길게 써서 답이 늦게 나와요. 이 글을 추론 과정이라고 불러요. Q 뒤의 숫자가 작을수록 파일은 작아지지만 답의 품질이 원본보다 떨어질 수 있어요.")

o = d.page("format", "2. 이름과 형식 읽기", "같은 Qwen3 0.6B를 올린 파일 형식 세 가지")
FM = [("safetensors", "만든 팀의 원본. 여러 도구에서 읽어요", 1503, "Qwen/Qwen3-0.6B", GRAY), ("GGUF · Q8_0", "llama.cpp와 Ollama에서 실행해요", 639, "Qwen/Qwen3-0.6B-GGUF", WHO), ("GGUF · Q4_K_M", "더 작게 줄인 GGUF", 396, "unsloth/Qwen3-0.6B-GGUF", WHO), ("MLX · 4bit", "Apple Silicon Mac용", 335, "mlx-community/Qwen3-0.6B-4bit", SLATE)]
for k, (h_, s_, mb, repo, c) in enumerate(FM):
    y = 206 + k * 178
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:620px;font-size:36px;font-weight:700;color:{c}", h_))
    o.append(p(f"position:absolute;left:96px;top:{y + 52}px;width:620px;font-size:26px;color:{INK}", s_))
    o.append(p(f"position:absolute;left:96px;top:{y + 90}px;width:620px;font-family:{MONO};font-size:22px;color:{GRAY}", repo))
    o.append(bar(740, y + 14, 900 * mb / 1503, 72, c, 1 + (k > 0), value=f"{mb:,}MB", fs=32))
o.append(caption(930, "Ollama로 받으려면 저장소 이름이나 파일 목록에 GGUF가 있는지 확인해요.", 3))
d.save("format", o, "같은 모델이라도 어떤 형식으로 저장하고 얼마나 압축했는지에 따라 크기가 달라요. 만든 팀이 올린 원본은 safetensors 형식이고 1,503MB예요. 3쪽에서 받지 못한 저장소에는 이 형식만 있었어요. 같은 모델을 8비트로 줄인 GGUF 파일은 639MB, 약 4비트로 줄인 파일은 396MB예요. 맨 아래의 MLX는 Apple Silicon Mac에서 쓰는 형식이에요. 형식은 파일에 데이터를 저장하는 방식이고, 압축은 숫자 하나하나를 줄이는 방법이에요. 둘은 따로 정하는 것이라 같은 GGUF라도 압축이 다른 파일을 고를 수 있어요. 파일 크기는 2026년 12월 23일에 각 저장소의 파일 목록에서 확인했어요.")

# ===== part 3
o = d.page("hfname", "3. 받아서 실행하기", "hf.co 뒤에 사용자, 저장소, 압축 적기")
FS = 60
seg = [("hf.co/", GRAY, "Hugging Face", "huggingface.co도 돼요"), ("Qwen", WHO, "사용자", "올린 사람이나 회사"), ("/", GRAY, None, None), ("Qwen3-0.6B-GGUF", USE, "저장소", "GGUF 파일이 있는 곳"), (":", GRAY, None, None), ("Q8_0", ZIP, "압축", "받을 파일을 정해요")]
x = 96 + (1728 - tw(HF8, FS)) / 2
labs = []
for t_, c, h_, s_ in seg:
    w = tw(t_, FS)
    o.append(p(f"position:absolute;left:{x:.0f}px;top:240px;font-family:{MONO};font-size:{FS}px;font-weight:700;color:{c};white-space:pre", e(t_)))
    if h_:
        labs.append((x + w / 2, c, h_, s_))
    x += w
for k, (cx, c, h_, s_) in enumerate(labs):
    bx = 96 + k * 440
    o.append(arrow(cx, 340, bx + 204, 460, c, k + 1, 4, 14))
    o.append(nbox(bx, 475, 408, 170, h_, c, s_, order=k + 1, fs=36, mono=False))
o.append(caption(720, "모델 페이지의 Use this model에서 Ollama를 고르면 명령을 복사할 수 있어요.", 5))
o.append(caption(786, "목록에 Ollama가 없으면 Hugging Face 설정의 Local Apps에서 켜요. 압축을 적지 않으면 Q4_K_M을 먼저 찾아요.", 5, color=GRAY, size=26))
o.append(why("압축까지 적어야 다른 컴퓨터에서도 같은 파일을 골라 받아요", 6))
d.save("hfname", o, "Hugging Face의 모델을 Ollama로 받을 때는 hf.co 뒤에 사용자, 저장소, 압축을 차례로 적어요. 사용자와 저장소는 슬래시로 나누고, 압축은 콜론 뒤에 적어요. 여기서는 모델을 만든 Qwen 팀이 직접 올린 GGUF 저장소를 골랐어요. 직접 적지 않고 모델 페이지의 Use this model 메뉴에서 Ollama를 골라 명령을 복사해도 돼요. 메뉴에 보이지 않으면 Hugging Face 설정의 Local Apps에서 Ollama를 켜세요. 압축을 적지 않으면 저장소에 Q4_K_M이 있을 때 그 파일을 받아요. 어떤 파일을 받는지 분명하게 하려면 파일 목록을 보고 압축까지 적으세요.")

o = d.page("pull", "3. 받아서 실행하기", "GGUF 저장소의 이름으로 모델 받기")
t = term("pull", [("cmd", f"ollama pull {HF8}")] + [("ok" if l == "success" else "out", l) for l in O("181-02").split("\n")], fs=38, lh=1.8)
o += [t.html(), t.under(1, 0, "Qwen3-0.6B-GGUF", USE), t.box(2, 3, "success", OK)]
y = 200 + t.h + 40
t2 = term("pull", [("cmd", "ollama ls")] + outs(O("181-09")), y=y, fs=32, lh=1.8)
o += [f'<div{rise(3)}>' + t2.html() + '</div>', t2.mark(4, 2, "639 MB", ZIP), t2.mark(4, 3, "396 MB", ZIP)]
o.append(caption(y + t2.h + 36, "둘 다 같은 0.6B 모델인데 압축 방식이 달라서 크기가 달라요.", 4))
d.save("pull", o, "이번에는 GGUF 저장소의 이름을 적어서 모델을 제대로 받았어요. 크기는 639MB예요. 화면은 이미 받은 컴퓨터에서 다시 실행한 결과라서 짧아요. ollama ls를 보면 이름이 hf.co로 시작해요. 질문할 때도 이 이름을 그대로 적어요. 이름 옆의 ID는 파일의 내용으로 만든 값이라, 다른 컴퓨터에서 받은 모델과 같은지 비교할 때 써요. 아래에 있는 396MB 모델은 unsloth라는 다른 사용자가 같은 모델을 더 작게 줄여 올린 파일이에요. 두 파일은 3강에서 비교해요.")

R3 = O("181-03")
FIRST, LASTL = R3.split("\n")[0], R3.split("\n")[-1]
o = d.page("run", "3. 받아서 실행하기", "라떼를 시간과 관련된 말로 설명한 0.6B 모델")
rows = [("cmd", f"ollama run {HF8} --think=false '라떼를 한 문장으로 소개해 주세요.'"), ("ai", FIRST), ("dim", f"… ({len(R3.split(chr(10))) - 3}줄 생략)"), ("ai", "</think>"), ("ai", LASTL)]
t = Term(96, 200, 1728, rows, fs=30, lh=1.7, sid="run")
o += [t.html(), t.mark(1, 0, "--think=false", USE)]
i = t.find("라테는")
o += [t.box(2, t.find("</think>"), "</think>", SIZE), t.rows_band(3, i, len(t.rows) - 1, ERR)]
y = 200 + t.h + 44
o.append(caption(y, "오류 없이 실행됐지만 답이 틀렸어요. 원인은 5파트에서 확인해요.", 4, size=34))
d.save("run", o, "상품 소개 글에는 외래어가 자주 나와서, 이 모델이 쉬운 외래어를 아는지 먼저 물어봤어요. 라떼를 소개해 달라고 했더니 커피 이야기는 없고 시간이 오래 지속되는 것을 나타내는 표현이라고 답했어요. 위쪽의 영어 글은 답하기 전에 쓴 추론 과정이고, 가운데는 길어서 생략했어요. 추론 과정을 끄는 --think=false를 붙였는데도 출력됐어요. 명령이 오류 없이 끝나도 답은 틀릴 수 있어요. 모델을 받으면 내 업무에서 쓸 질문부터 넣어 보세요.")

# ===== part 4
o = d.page("card", "4. 모델 카드와 라이선스", "모델 카드에서 찾을 여섯 가지")
C_ = [["올린 곳", "Qwen", "모델을 만든 팀이 올렸나요"], ["원본", "Qwen/Qwen3-0.6B", "어떤 모델을 변환했나요"], ["하는 일", "text-generation", "내가 맡길 일과 맞나요"], ["파일", "Qwen3-0.6B-Q8_0.gguf · 639MB", "내 도구와 메모리에 맞나요"],
      ["라이선스", "apache-2.0", "내 업무에 써도 되나요"], ["접근 조건", "동의 없이 받을 수 있음", "먼저 동의해야 하나요"]]
o.append(table(96, 196, 1728, [("찾을 항목", 300), ("Qwen/Qwen3-0.6B-GGUF의 값", 760), ("확인할 내용", 668)], C_, fs=32, rowh=108, attrs=STAGGER(1, 80), colors={(3, 1): ZIP, (4, 1): OK}))
o.append(caption(950, "변환본의 카드에 설명이 부족하면 원본의 카드도 열어 봐요.", 2))
d.save("card", o, "모델 카드는 처음부터 다 읽기에는 길어요. 여섯 가지 항목부터 찾아보세요. 가운데 열은 방금 받은 저장소에서 2026년 12월 23일에 읽은 값이에요. 누가 올렸는지, 원본이 무엇인지, 어떤 일을 하는 모델인지 확인해요. 파일 형식과 크기는 Files and versions 탭에 있고, 라이선스는 저장소 이름 아래에 나와요. 조건에 동의해야 받을 수 있는 모델이면 페이지에 안내가 나와요. 카드는 모델을 올린 사람이 쓴 글이니, 성능이 좋다는 설명은 그대로 믿지 말고 직접 시험해 보세요.", part=("p4", "모델 카드와 라이선스"))

L1 = O("181-01").split("\n")
o = d.page("show", "4. 모델 카드와 라이선스", "받은 모델의 정보는 ollama show로 확인해요")
half = L1.index("  Parameters")
lic = L1.index("  License")
rows = [("cmd", f"ollama show {M}")] + [("out", l) for l in L1[:half - 1]] + [("dim", "… (Parameters 부분 생략)")] + [("out", l) for l in L1[lic:]]
t = term("show", rows, y=190, fs=27, lh=1.38)
o.append(t.html())
for n, w_, c, tx in ((1, "4.0B", SIZE, "이름의 4b"), (2, "Q4_K_M", ZIP, "이름의 q4_K_M"), (3, "262144", SLATE, "한 번에 읽을 수 있는 글의 길이(3강)"), (4, "completion", USE, "글 만들기"), (5, "Apache License", OK, "라이선스 원문의 첫 줄")):
    i = t.find(w_)
    o += [t.mark(n, i, w_, c), t.tag(n, i, tx, c)]
o.append(caption(190 + t.h + 20, "Capabilities에 vision이 있으면 사진도 입력할 수 있어요. 이 모델에는 없어요.", 6))
d.save("show", o, "받아 둔 모델의 크기, 압축, 기능, 라이선스는 ollama show로 볼 수 있어요. 화면은 1강부터 쓴 qwen3 4b예요. 이름에서 읽은 4b와 q4_K_M이 parameters와 quantization에도 나와요. context length는 한 번에 읽을 수 있는 글의 최대 길이이고, 3강에서 메모리와 함께 배워요. Capabilities에는 모델이 할 수 있는 일이 나와요. completion은 글 만들기이고, vision이 있으면 사진도 입력할 수 있어요. 이 모델에는 thinking도 있는데 1강에서는 추론 과정 없이 바로 답했죠. 목록에 있는 기능이라도 쓰기 전에 한 번 실행해 보세요. 맨 아래는 라이선스 원문의 앞부분이에요. Parameters 부분은 화면에서 생략했어요.")

o = d.page("lic", "4. 모델 카드와 라이선스", "내려받을 수 있어도 업무에 못 쓰는 모델이 있어요")
LI = [["Qwen3, Qwen3.5, gpt-oss", "Apache 2.0", "상업적으로 써도 돼요. 남에게 넘길 때 라이선스 글도 전달해요"], ["EXAONE 4.5", "EXAONE 라이선스", "연구와 교육에만 쓸 수 있어요. 상업적 이용은 금지예요"], ["Kanana 2 decide", "Kanana Open License", "내 서비스에 쓸 수 있어요. API로 되팔려면 따로 계약해요"], ["d1-omni", "LFM 라이선스", "연 매출 1,000만 달러 이상인 회사는 상업적으로 못 써요"]]
o.append(table(96, 200, 1728, [("모델", 440), ("라이선스", 400), ("업무에 쓸 때 확인할 조건", 888)], LI, fs=32, rowh=136, attrs=STAGGER(1, 100), colors={(0, 1): OK, (1, 1): ERR, (2, 1): SIZE, (3, 1): SIZE}))
y = 200 + table_h(LI, 136) + 40
o.append(caption(y, "EXAONE 4.5는 동의 절차 없이 받을 수 있지만 쇼핑몰 업무에는 쓸 수 없어요.", 2, color=ERR, size=34))
o.append(caption(y + 66, "2026-12-23에 읽은 내용이에요. 서비스를 공개하기 전에 원문을 다시 읽고 담당자에게 확인해요.", 2, color=GRAY, size=26))
d.save("lic", o, "파일을 누구나 받을 수 있는 모델이라도 어디까지 써도 되는지는 라이선스마다 달라요. Apache 2.0은 상업적으로 써도 되고, 다른 사람에게 넘길 때 라이선스 글을 함께 전달하면 돼요. EXAONE 4.5는 연구와 교육에만 쓸 수 있어요. 동의 절차 없이 바로 받을 수 있어서 모르고 업무에 쓰기 쉬워요. Kanana 2 decide는 내 서비스에 쓸 수 있지만, API로 되팔거나 기기에 넣어 제공하려면 따로 계약해야 해요. LFM 라이선스는 연 매출이 1,000만 달러 이상인 회사의 상업적 이용을 허락하지 않아요. 라이선스를 읽을 때는 이 표처럼 상업적 이용이 되는지, 되팔 수 있는지, 회사 규모 제한이 있는지 찾아보세요. 라이선스는 바뀔 수 있으니 서비스를 공개하기 전에 원문을 다시 읽고 담당자에게 확인하세요.")

o = d.page("gated", "4. 모델 카드와 라이선스", "조건에 동의해야 받을 수 있는 모델")
G_ = [("1", "모델 페이지에 로그인해요", "Hugging Face 계정이 필요해요"), ("2", "조건을 읽고 접근을 신청해요", "보통 사용자 이름과 이메일이 모델을 올린 사람에게 전달돼요"), ("3", "승인을 받아요", "바로 승인되는 모델도 있고, 기다려야 하는 모델도 있어요")]
for k, (n, a_, b_) in enumerate(G_):
    y = 220 + k * 190
    o.append(f'<div{rise(k + 1)}>' + badge(96, y + 24, n, SIZE, None, 84) + p(f"position:absolute;left:230px;top:{y + 8}px;font-size:46px;font-weight:700;color:{INK};white-space:nowrap", a_)
             + p(f"position:absolute;left:230px;top:{y + 78}px;font-size:32px;color:{SUB};white-space:nowrap", b_) + '</div>')
o.append(caption(820, "이런 모델을 gated 모델이라고 해요. 오늘 실습에서는 동의가 필요 없는 모델만 써요.", 4))
d.save("gated", o, "모델 페이지를 열었는데 접근을 신청하라는 안내가 나오면 gated 모델이에요. 로그인해서 조건을 읽고 신청하면, 보통 내 사용자 이름과 이메일 주소가 모델을 올린 사람에게 전달돼요. 신청하자마자 승인되는 모델도 있고, 사람이 하나씩 확인하는 모델도 있어요. 회사 업무에 쓸 모델이라면 개인 계정과 회사 계정 가운데 무엇으로 신청할지 먼저 정하세요. 오늘은 동의가 필요 없는 모델로만 실습해요. 로그인하지 않고 이런 모델을 받으면 어떤 오류가 나는지는 다음 파트에서 볼게요.")

# ===== part 5
o = d.page("e_tag", "5. 오류와 틀린 답", "not a valid quantization scheme: 없는 압축을 적었을 때")
t = Term(96, 200, 1728, [("cmd", "ollama pull hf.co/Qwen/Qwen3-0.6B-GGUF:Q9_9"), ("err", O("181-06"))], fs=34, lh=1.8, sid="e_tag")
o += [t.html(), t.box(1, 0, "Q9_9", ERR), t.mark(2, t.find("not a valid"), "not a valid", ERR)]
y = 200 + t.h + 46
o.append(caption(y, "저장소마다 올라온 파일이 달라요. 파일 목록을 보고 압축 이름을 그대로 옮겨 적어요.", 3))
o.append(table(96, y + 70, 1728, [("저장소", 700), ("2026-12-23에 있던 GGUF 파일", 1028)], [["Qwen/Qwen3-0.6B-GGUF", "Q8_0 한 개"], ["unsloth/Qwen3-0.6B-GGUF", "가장 작은 IQ1_S부터 가장 큰 BF16까지 스물여섯 개"]], fs=32, rowh=96, attrs=STAGGER(4), mono_cols=(0,)))
d.save("e_tag", o, "이 오류는 저장소에 없는 압축 이름을 적었을 때 나와요. 메시지의 tag는 콜론 뒤에 적은 값이에요. 압축 이름에 오타가 있어도 같은 오류가 나요. 저장소마다 올라온 파일이 달라서, Qwen이 올린 저장소에는 Q8_0 하나만 있고 unsloth가 올린 저장소에는 스물여섯 개가 있어요. 모델 페이지의 Files and versions에서 파일 이름을 확인하고 압축 부분을 그대로 옮겨 적으세요.", part=("p5", "오류와 틀린 답"))

o = d.page("e_gated", "5. 오류와 틀린 답", "동의가 필요한 저장소에서 나온 오류")
t = Term(96, 200, 1728, [("cmd", "ollama pull hf.co/google/gemma-3-1b-it-qat-q4_0-gguf"), ("err", O("181-08"))], fs=34, lh=1.8, sid="e_gated")
o += [t.html(), t.under(1, 0, "google/gemma-3-1b-it-qat-q4_0-gguf", SIZE), t.mark(2, t.find("does not match"), "does not match", ERR)]
y = 200 + t.h + 56
o.append(caption(y, "조건에 먼저 동의해야 하는 저장소인데, 오류 메시지에는 그런 말이 없어요.", 3, size=34))
o.append(caption(y + 76, "형식이 맞는데도 받지 못하면 모델 페이지에 접근 신청 안내가 있는지 확인해요.", 4, color=WHO, size=34))
d.save("e_gated", o, "형식이 맞는데도 받지 못하면 모델 페이지에서 접근 조건을 확인해 보세요. 구글이 올린 Gemma 3 저장소를 로그인하지 않고 받아 봤어요. 이름에 gguf가 있으니 받을 수 있을 것 같은데, huggingface.co와 hf.co가 다르다는 오류가 나왔어요. 메시지만 읽으면 무엇이 문제인지 알기 어려워요. 모델 페이지를 열어 보니 조건에 동의하고 승인을 받아야 하는 저장소였어요. Ollama 0.40.25에서 나온 메시지라서 버전이 다르면 내용도 다를 수 있어요.")

o = d.page("trap", "5. 오류와 틀린 답", "라떼를 영어 낱말 late로 읽은 0.6B 모델")
t = Term(96, 200, 1728, [("you", "라떼를 한 문장으로 소개해 주세요."), ("ai", LASTL)], fs=38, lh=1.8, title="질문과 0.6B 모델의 답", sid="trap")
o += [t.html(), t.ring(1, t.find("시간이 오래"), "시간이 오래 지속되는 것", ERR)]
y = 200 + t.h + 56
o.append(caption(y, "추론 과정을 보면 라떼를 영어 낱말 late(늦은)로 읽었어요.", 2, size=36))
o.append(caption(y + 80, "작은 모델은 메모리를 적게 쓰는 대신 틀린 답이 더 자주 나와요.", 3, size=36))
o.append(caption(y + 160, "실제 업무에서 쓸 질문 세 개를 넣어 보고 정해요.", 4, size=36, color=WHO))
d.save("trap", o, "3파트에서 받은 답이 왜 틀렸는지는 먼저 출력된 추론 과정에 나와 있어요. 영어 글을 읽어 보면 라떼를 영어 낱말 late로 잘못 읽었어요. 그래서 시간이 오래 지속되는 것을 나타내는 표현이라고 답했어요. 문장이 자연스러워서, 낯선 상품 이름이었다면 틀린 줄 모르고 넘어갔을 거예요. 0.6B는 아주 작은 모델이라 한국어 낱말을 이렇게 잘못 읽는 일이 있어요. 그래도 작은 모델로 충분한 일이 있으니, 모델을 받으면 실제 업무에서 쓸 질문을 세 개 정도 넣어 보세요. 답이 틀리면 한 단계 큰 모델에 같은 질문을 해요.")

# ===== part 6
def job(sid, title, facts, pick, color, whyline, note, part=None):
    o = d.page(sid, "6. 업무에 적용하기", title)
    o.append(table(96, 200, 1100, [("확인한 것", 260), ("읽은 내용", 840)], facts, fs=32, rowh=124, attrs=STAGGER(1, 90)))
    o.append(f'<div{rise(2)}>' + nbox(1260, 260, 564, 230, pick, color, fs=46, mono=False) + '</div>')
    o.append(p(f"position:absolute;left:1260px;top:520px;width:564px;font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", whyline, rise(3)))
    d.save(sid, o, note, part=part)


job("j_shop", "쇼핑몰 안내문을 쓸 모델 고르기", [["이름", "후보 둘. EXAONE 4.5 33B, qwen3 4b instruct"], ["형식", "qwen3 4b는 Ollama 라이브러리에 있어요"], ["모델 카드", "qwen3 4b는 2.5GB이고 글을 만들어요"], ["라이선스", "EXAONE은 상업적 이용 금지, qwen3는 Apache 2.0"]], "qwen3 4b", OK, "쇼핑몰 업무는 상업적 이용이라서 EXAONE이 먼저 빠졌어요.",
    "첫 번째 업무에서는 쇼핑몰 안내문의 초안을 쓸 모델을 골라요. 후보 두 개 가운데 EXAONE 4.5는 연구와 교육에만 쓸 수 있어서 먼저 빠졌어요. 원본 파일 두 개의 크기를 더하면 68GB가 넘어서 노트북에서 실행하기도 어려워요. 남은 qwen3 4b는 Apache 2.0 라이선스이고 Ollama 라이브러리에서 바로 받을 수 있어요. 라이선스를 나중에 읽었다면 쓰지도 못할 파일을 68GB 넘게 받을 뻔했어요.", part=("p6", "업무에 적용하기"))
job("j_friend", "추천받은 저장소에서 올린 사람과 원본 확인하기", [["이름", "처음 보는 사용자가 올린 GGUF"], ["형식", "GGUF 파일이 있어요"], ["모델 카드", "원본이 무엇인지 적혀 있지 않아요"], ["라이선스", "적혀 있지 않아요"]], "받지 않기", ERR, "원본과 라이선스를 모르면 업무에 쓰지 않아요. 만든 팀의 저장소를 찾아요.",
    "두 번째는 지인이 좋은 모델이라며 저장소 주소를 보내 준 상황이에요. 연습하려고 지은 예예요. GGUF 파일이라서 내려받을 수는 있어요. 하지만 카드에 원본 모델도 라이선스도 적혀 있지 않아서 업무에 써도 되는지 판단할 수 없어요. 이럴 때는 모델을 만든 팀이 올린 저장소나 원본을 밝힌 변환본을 찾으세요. 누구나 모델을 올릴 수 있는 사이트라, 많은 사람이 내려받은 모델이라도 원본과 라이선스는 직접 확인해야 해요. 회사에서는 확인을 마친 모델의 저장소, ID, 라이선스, 확인한 날짜를 목록으로 적어 두고 함께 써요.")
job("j_mac", "맥에서만 쓸 모델이라면 MLX 파일도 후보예요", [["이름", "Qwen3-0.6B-4bit"], ["형식", "MLX. 확장자는 safetensors예요"], ["모델 카드", "원본은 Qwen/Qwen3-0.6B, 335MB"], ["라이선스", "Apache 2.0"]], "도구부터 정하기", SIZE, "Windows를 쓰는 동료와 함께 쓰려면 GGUF를 골라요.",
    "세 번째는 Apple Silicon Mac에서 쓸 모델을 고르는 업무예요. MLX는 맥에서 쓰는 형식이라 Windows 컴퓨터에서는 쓸 수 없어요. 확장자가 safetensors라서 원본 파일과 헷갈리기 쉬우니 저장소 이름이나 모델 카드에서 MLX인지 확인하세요. 팀에 Windows를 쓰는 사람이 있으면 모두가 쓸 수 있는 GGUF를 골라요. 실행할 도구를 먼저 정하면 어떤 형식을 받아야 하는지도 정해져요. 도구는 4강에서 비교해요.")

d.trouble([["Repository is not GGUF or is not …", "저장소에 GGUF 파일이 없어요", "이름에 GGUF가 있는 저장소를 찾아요"],
           ["not a valid quantization scheme", "콜론 뒤의 압축이 저장소에 없어요", "Files and versions에서 이름을 확인해요"],
           ["realm host … does not match …", "동의가 필요한 저장소에서 나왔어요", "모델 페이지의 접근 안내를 확인해요"],
           ["… file does not exist", "Ollama 라이브러리에 그 이름이 없어요", "앞에 hf.co/를 붙였는지 확인해요"],
           ["답 앞에 긴 영어 글이 나와요", "답하기 전에 쓴 추론 과정이에요", "instruct가 붙은 모델을 써 봐요"],
           ["질문과 관계없는 답이 나와요", "모델이 너무 작을 수 있어요", "한 단계 큰 모델에 같은 질문을 해요"]],
          "오늘 나온 오류를 메시지로 찾아보는 표예요. 맨 위 세 줄은 모두 hf.co 이름으로 모델을 받을 때 나와요. 형식, 압축 이름, 접근 조건을 차례로 확인하세요. 넷째 줄은 1강에서도 봤어요. hf.co를 빼고 적으면 Ollama 라이브러리에서 찾기 때문에 이 오류가 나요. 아래 두 줄은 오류 없이 이상한 답이 나왔을 때 확인해요.", fs=26, rowh=104)
d.recap([("이름에서 크기를 볼 때", "4b", "파라미터 약 40억 개", SIZE), ("지시를 따르는 모델을 고를 때", "instruct", "it이나 chat이 붙은 모델도 같아요", USE), ("압축 방식을 볼 때", "Q4_K_M, Q8_0", "숫자가 작을수록 파일도 작아요", ZIP),
         ("Hugging Face 모델을 받을 때", "hf.co/…", "ollama pull hf.co/사용자/저장소:압축", WHO), ("받은 모델을 확인할 때", "ollama show", "ollama show 모델이름", WHO), ("라이선스 원문을 볼 때", "--license", "ollama show 모델이름 --license", OK)],
        "2.5GB 모델이 메모리를 41GB 넘게 쓴 이유를 계산하고, 내 컴퓨터에 맞는 크기를 골라요.",
        "오늘 배운 내용을 상황별로 모았어요. 이름에서 크기, 용도, 압축을 읽고, Hugging Face의 GGUF 모델은 hf.co로 시작하는 이름으로 받아요. 받은 모델의 정보는 ollama show로 확인하고, --license를 붙이면 라이선스 원문을 볼 수 있어요. 다음 강의에서는 모델의 크기를 다뤄요. 2.5GB 파일이 메모리를 41GB 넘게 쓴 이유를 직접 계산해요.")
d.cheatsheet("모델 찾아 받기", ("받기 전에 확인할 것", USE, [("4B, 0.6B", "파라미터 개수. 많을수록 메모리를 많이 써요"), ("instruct, it", "지시를 따르도록 더 학습한 모델"), ("Q4_K_M, Q8_0", "압축 방식. 숫자가 작을수록 파일도 작아요"), ("GGUF", "Ollama로 받을 수 있는 파일 형식"), ("safetensors", "원본의 형식. MLX 파일도 이 확장자를 써요"), ("원본", "어떤 모델을 변환했는지 확인해요"), ("라이선스", "내 업무에 써도 되는지 확인해요"), ("gated", "동의하고 승인받아야 받을 수 있어요")]),
             ("명령과 기록", WHO, [("ollama pull hf.co/…", "사용자/저장소:압축까지 적어요"), ("ollama run hf.co/…", "받을 때와 같은 이름을 적어요"), ("ollama show 이름", "크기, 압축, 기능 보기"), ("… show 이름 --license", "라이선스 원문 보기"), ("ollama ls", "받아 둔 모델의 이름과 ID 보기"), ("ollama rm 이름", "쓰지 않는 모델 지우기"), ("실무에서 적어 둘 것", "저장소, 압축, ID, 라이선스, 확인한 날짜")]),
             "오늘 내용을 한 장으로 모았어요. 새 모델을 고를 때는 왼쪽 목록을 위에서부터 확인하세요. 오른쪽은 명령이고, 맨 아래에는 회사에서 모델을 쓸 때 기록할 항목을 적었어요. 올린 사람이 파일을 바꾸면 이름이 같아도 다른 모델을 받을 수 있어요. 그래서 ollama ls에 나오는 ID까지 적어 둬요.", kw=(270, 350))

ORDER = ["cover", "toc", "stuck", "map", "order", "pieces", "words", "format", "hfname", "pull", "run", "card", "show", "lic", "gated", "e_tag", "e_gated", "trap", "j_shop", "j_friend", "j_mac", "trouble", "recap", "cheatsheet"]
d.sections["p3"] = {"description": "받아서 실행하기", "start": "hfname"}
d.finish(ORDER, [("Search", TEAL, "들어가기", "stuck", "order"), ("Key", PUR, "이름과 형식 읽기", "pieces", "format"), ("Tool", BL, "받아서 실행하기", "hfname", "run"), ("Lock", OR, "모델 카드와 라이선스", "card", "gated"), ("Warning", RED, "오류와 틀린 답", "e_tag", "trap"), ("Settings", GR, "업무에 적용하기", "j_shop", "j_mac")],
         "오늘은 여섯 파트로 진행해요. 먼저 Hugging Face에서 본 이름을 그대로 적으면 왜 모델을 받지 못하는지 봐요. 모델 이름과 파일 형식을 읽는 법을 배운 다음, GGUF 저장소에서 모델을 받아 실행해요. 이어서 모델 카드와 라이선스를 읽고, 자주 나는 오류를 해결해요. 마지막에는 업무 세 가지에 쓸 모델을 골라 봐요.")
