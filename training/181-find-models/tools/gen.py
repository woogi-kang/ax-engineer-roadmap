"""Generates every slide of "모델은 어디서 찾나요" (로컬 LLM 시작하기 2강) and slides/deck.json.

Story: a model page on Hugging Face looks good, but `ollama pull hf.co/Qwen/Qwen3-0.6B` stops with "Repository is not GGUF".
Part 1 shows that scene and where models live. Part 2 reads the long name of 1강 piece by piece, then the three file
formats. Part 3 pulls and runs a GGUF repository. Part 4 reads the model card, ollama show and the license. Part 5 is
real errors and the small-model trap (라떼 becomes a word about time). Part 6 is three real jobs.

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
RUNN = " 출력은 2026-12-23에 Ollama 0.40.25로 실제로 받은 결과예요."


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
for k, (t_, c) in enumerate((("이름", TEAL), ("크기", OR), ("쓰임", BL), ("압축", PUR))):
    art.append(p(f"position:absolute;left:{1090 + k * 180}px;top:480px;width:160px;text-align:center;font-size:32px;font-weight:700;color:{LT[c]}", t_, rise(2) + DELAY(k * 90)))
d.cover(["모델은", "어디서 찾나요"], ["긴 이름을 조각으로 읽고", "Hugging Face의 모델을 받아 써요"], art,
        "1강에서는 모델 이름을 그대로 복사해서 썼어요. 오늘은 그 이름을 읽어요. 이름 안에 만든 곳, 크기, 쓰임, 압축 방식이 들어 있어요. 이름을 읽을 수 있으면 모델이 모여 있는 곳에서 직접 골라 받을 수 있어요. Hugging Face에서 찾은 모델을 Ollama로 실행하고, 일에 써도 되는지 라이선스까지 확인해요.")

# ===== part 1
o = d.page("stuck", "1. 들어가기", "Hugging Face에서 본 이름을 그대로 넣었더니 막혔어요")
t = term("stuck", [("cmd", "ollama pull hf.co/Qwen/Qwen3-0.6B"), ("err", O("181-07"))], fs=34, lh=1.9)
o += [t.html(), t.under(1, 0, "Qwen/Qwen3-0.6B", WHO), t.mark(2, 1, "Repository is not GGUF", ERR)]
y = 200 + t.h + 60
o.append(caption(y, "저장소는 있는데 Ollama가 바로 읽을 수 있는 형식이 아니라는 말이에요.", 3, size=34))
o.append(caption(y + 70, "같은 모델이 다른 저장소에 GGUF라는 형식으로도 올라와 있어요. 3파트에서 그쪽을 받아요.", 4, color=WHO, size=34))
d.save("stuck", o, "Hugging Face라는 사이트에서 작은 모델 하나를 찾았어요. Qwen이 만든 Qwen3 0.6B예요. 주소를 복사해서 1강에서 배운 ollama pull에 넣었더니 이 오류가 나왔어요. 저장소가 GGUF가 아니거나 llama.cpp와 맞지 않는다고 해요. 모델이 없다는 말이 아니라, 파일 형식이 다르다는 말이에요. llama.cpp는 Ollama가 안에서 쓰는 실행 프로그램이에요. 같은 모델을 GGUF로 바꿔 올린 저장소를 찾으면 돼요. 그러려면 이름과 형식을 읽을 줄 알아야 해요." + RUNN, part=("p1", "들어가기"))

o = d.page("map", "1. 들어가기", "모델을 찾는 곳은 여러 곳이고, 원본은 대개 Hugging Face에 있어요")
o.append(nbox(96, 380, 520, 260, "Hugging Face", SIZE, "만든 곳이 올린 원본과 다른 사람이 바꾼 변환본", order=1, fs=42, mono=False))
SP = [("Ollama", "자체 라이브러리나 hf.co 이름으로 받아요", WHO), ("LM Studio", "앱 안에서 찾아 받아요", SLATE), ("Docker Model Runner", "docker model pull로 받아요", SLATE)]
for k, (h_, s_, c) in enumerate(SP):
    y = 220 + k * 220
    o.append(nbox(1100, y, 724, 160, h_, c, s_, order=2, fs=36, mono=False, attrs=DELAY(k * 100)))
    o.append(arrow(632, 510, 1084, y + 80, c, 2, 5, 18))
o.append(p(f"position:absolute;left:96px;top:660px;width:520px;text-align:center;font-size:28px;font-weight:700;color:{SIZE}", "모델 카드와 라이선스도 여기서 읽어요", fade(1)))
o.append(caption(890, "오늘은 Hugging Face에서 찾아 Ollama로 실행해요. 나머지 도구는 4강에서 비교해요.", 3))
d.save("map", o, "모델이 모이는 곳을 그려 봤어요. 왼쪽 Hugging Face에는 모델을 만든 곳이 올린 원본과, 다른 사람이 형식을 바꿔 올린 변환본이 함께 있어요. 오른쪽은 받아서 실행하는 도구들이에요. Ollama는 두 길이 있어요. 바로 실행하게 묶어 둔 Ollama 라이브러리에서 받거나, Hugging Face 이름을 직접 적어서 받아요. 1강에서 쓴 이름은 라이브러리 이름이에요. LM Studio는 앱 화면에서 Hugging Face 모델을 검색해 받고, Docker Model Runner는 docker model pull 명령으로 받아요. 도구마다 화면은 달라도 모델의 출처와 라이선스는 Hugging Face의 모델 카드에서 읽을 때가 많아요. 모든 모델이 Hugging Face에 있는 것은 아니에요.")

o = d.page("order", "1. 들어가기", "받기 전에 네 가지를 차례로 읽어요")
ST = [("이름", "크기와 쓰임이 내 일에 맞나요", USE), ("형식", "GGUF 파일이 있나요", ZIP), ("카드", "언어와 입력 종류가 맞나요", WHO), ("라이선스", "이 일에 써도 되나요", ERR)]
for k, (a_, b_, c) in enumerate(ST):
    y = 210 + k * 176
    o.append(f'<div{rise(k + 1)}>' + badge(96, y + 24, k + 1, c, None, 84) + p(f"position:absolute;left:230px;top:{y + 20}px;width:380px;font-size:52px;font-weight:700;color:{c};white-space:nowrap", a_)
             + p(f"position:absolute;left:640px;top:{y + 34}px;font-size:38px;color:{INK};white-space:nowrap", b_) + '</div>')
d.save("order", o, "오늘의 큰 그림이에요. 모델을 받기 전에 네 가지를 차례로 읽어요. 이름에서 크기와 쓰임을 보고, 파일 목록에서 형식을 봐요. 모델 카드는 만든 곳이 적은 소개 글이에요. 어떤 언어와 입력을 받는지 읽어요. 마지막으로 라이선스예요. 받아지는 것과 일에 써도 되는 것은 달라요. 받는 데 몇 분, 큰 모델은 몇십 분이 걸리니 먼저 읽는 쪽이 빨라요. 파트 순서도 이 순서예요.")

# ===== part 2
o = d.page("pieces", "2. 이름과 형식 읽기", "긴 이름은 조각 다섯 개로 나눠 읽어요")
FS = 62
seg = [("qwen3", WHO, "모델 이름", "Qwen 팀의 3세대"), (":", GRAY, None, None), ("4b", SIZE, "크기", "숫자 약 40억 개"), ("-", GRAY, None, None), ("instruct", USE, "쓰임", "부탁을 따르게 다듬음"), ("-", GRAY, None, None),
       ("2507", SLATE, "나온 때", "2025년 7월 버전"), ("-", GRAY, None, None), ("q4_K_M", ZIP, "압축", "숫자를 약 4비트로")]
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
o.append(caption(760, "b는 billion, 10억이에요. 모델 안에 든 숫자(파라미터)의 개수를 세요.", 6))
o.append(why("이름만 읽어도 받을 파일이 얼마나 크고 무엇에 쓰는 모델인지 짐작할 수 있어요", 6))
d.save("pieces", o, "1강에서 복사해 쓴 이름이에요. 쌍점 앞의 qwen3이 모델 이름이고, 뒤가 어떤 판인지예요. 4b는 크기예요. 모델은 숫자를 아주 많이 모아 둔 파일인데, 그 숫자를 파라미터라고 불러요. b는 10억이라 4b면 약 40억 개예요. instruct는 사람의 부탁을 따르게 다듬은 판이라는 뜻이에요. 2507은 2025년 7월에 나온 버전이에요. 맨 뒤 q4_K_M은 압축 방식이에요. 숫자 하나를 약 4비트로 줄여 적어서 파일이 작아져요. 압축을 양자화라고 불러요. 모델마다 이름 짓는 법이 조금씩 달라서, 모르는 조각은 모델 카드에서 확인해요.", part=("p2", "이름과 형식 읽기"))

o = d.page("words", "2. 이름과 형식 읽기", "이름에 자주 나오는 조각을 뜻으로 읽어요")
W_ = [["0.6B, 4B, 32B", "파라미터 개수. 클수록 메모리를 많이 써요", "3강에서 셈해요"], ["30B-A3B", "전체는 30B, 한 번에 쓰는 것은 3B", "3강에서 봐요"], ["base", "글을 이어 쓰기만 배운 판", "질문에 답하는 일에는 안 맞아요"],
      ["instruct, it, chat", "부탁을 따르게 다듬은 판", "처음 쓸 때 골라요"], ["thinking", "답하기 전에 생각 글을 쓰는 판", "답이 늦게 나와요"], ["Q4_K_M, Q8_0", "숫자 하나를 약 4비트, 약 8비트로 줄임", "8비트 파일이 더 커요"]]
o.append(table(96, 196, 1728, [("이름 조각", 460), ("뜻", 748), ("골라 쓸 때", 520)], W_, fs=32, rowh=112, attrs=STAGGER(1, 80), colors={(r, 0): c for r, c in enumerate((SIZE, SIZE, USE, USE, USE, ZIP))}, mono_cols=(0,)))
d.save("words", o, "다른 모델 이름에서도 자주 만나는 조각을 모았어요. B 앞의 숫자는 파라미터 개수예요. 30B-A3B처럼 A가 붙으면 숫자는 300억 개를 갖고 있지만 한 번에 30억 개만 골라 쓴다는 뜻이에요. 메모리를 셈할 때 어느 쪽 숫자를 봐야 하는지는 3강에서 봐요. base는 글을 이어 쓰기만 배워서 질문을 해도 답 대신 질문을 이어 쓸 수 있어요. 처음에는 instruct나 it, chat이 붙은 것을 골라요. thinking은 답하기 전에 긴 생각 글을 먼저 써요. Q 뒤의 숫자는 압축 정도예요. 숫자가 작을수록 파일이 작아지고, 원본과 멀어져요.")

o = d.page("format", "2. 이름과 형식 읽기", "같은 Qwen3 0.6B가 파일 형식 세 가지로 올라와 있어요")
FM = [("safetensors", "원본. 여러 도구가 읽어요", 1503, "Qwen/Qwen3-0.6B", GRAY), ("GGUF · Q8_0", "llama.cpp와 Ollama가 읽어요", 639, "Qwen/Qwen3-0.6B-GGUF", WHO), ("GGUF · Q4_K_M", "더 줄인 GGUF", 396, "unsloth/Qwen3-0.6B-GGUF", WHO), ("MLX · 4bit", "Apple Silicon Mac용", 335, "mlx-community/Qwen3-0.6B-4bit", SLATE)]
for k, (h_, s_, mb, repo, c) in enumerate(FM):
    y = 206 + k * 178
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:620px;font-size:36px;font-weight:700;color:{c}", h_))
    o.append(p(f"position:absolute;left:96px;top:{y + 52}px;width:620px;font-size:26px;color:{INK}", s_))
    o.append(p(f"position:absolute;left:96px;top:{y + 90}px;width:620px;font-family:{MONO};font-size:22px;color:{GRAY}", repo))
    o.append(bar(740, y + 14, 900 * mb / 1503, 72, c, 1 + (k > 0), value=f"{mb:,}MB", fs=32))
o.append(caption(930, "Ollama로 받을 때는 저장소 이름이나 파일 목록에서 GGUF를 먼저 찾아요.", 3))
d.save("format", o, "들어가기에서 막힌 까닭이 여기 있어요. 만든 곳이 올린 원본은 safetensors라는 형식이에요. 파일이 1,503MB예요. 같은 모델을 GGUF로 바꾸고 8비트로 줄인 파일은 639MB, 4비트 가까이 줄인 파일은 396MB예요. 맨 아래 MLX는 Apple Silicon Mac에서 쓰는 형식이에요. 형식은 파일을 담는 틀이고, 압축은 숫자를 줄이는 방법이라 서로 다른 이야기예요. GGUF 안에도 여러 압축이 있어요. 크기는 2026년 12월 23일에 각 저장소의 파일 목록에서 읽었어요.")

# ===== part 3
o = d.page("hfname", "3. 받아서 실행하기", "hf.co 뒤에 사용자, 저장소, 압축을 적어요")
FS = 60
seg = [("hf.co/", GRAY, "Hugging Face", "huggingface.co도 돼요"), ("Qwen", WHO, "사용자", "올린 사람이나 회사"), ("/", GRAY, None, None), ("Qwen3-0.6B-GGUF", USE, "저장소", "GGUF가 든 곳"), (":", GRAY, None, None), ("Q8_0", ZIP, "압축", "파일 하나를 골라요")]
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
o.append(caption(720, "모델 페이지의 Use this model에서 Ollama를 고르면 이 이름이 든 명령을 복사할 수 있어요.", 5))
o.append(caption(786, "목록에 Ollama가 없으면 Hugging Face 설정의 Local Apps에서 켜요. 압축을 안 적으면 Q4_K_M이 있을 때 그것을 골라요.", 5, color=GRAY, size=26))
o.append(why("압축까지 적어 두면 다른 컴퓨터에서도 같은 압축으로 받아요", 6))
d.save("hfname", o, "Hugging Face의 모델을 Ollama로 부르는 이름이에요. hf.co 다음에 올린 사용자, 저장소, 쌍점 뒤에 압축을 적어요. 여기서는 모델을 만든 Qwen이 직접 올린 GGUF 저장소를 골랐어요. 손으로 치지 않아도 돼요. 모델 페이지의 Use this model 메뉴에서 Ollama를 고르면 명령을 복사할 수 있어요. 메뉴에 안 보이면 Hugging Face 설정의 Local Apps에서 Ollama를 켜요. 압축을 안 적으면 저장소에 Q4_K_M이 있을 때 그 파일을 받아요. 저장소마다 든 파일이 다르니 파일 목록을 보고 적는 습관을 들여요.")

o = d.page("pull", "3. 받아서 실행하기", "pull에 이 이름을 그대로 넣으면 받아져요")
t = term("pull", [("cmd", f"ollama pull {HF8}")] + [("ok" if l == "success" else "out", l) for l in O("181-02").split("\n")], fs=38, lh=1.8)
o += [t.html(), t.under(1, 0, "Qwen3-0.6B-GGUF", USE), t.box(2, 3, "success", OK)]
y = 200 + t.h + 40
t2 = term("pull", [("cmd", "ollama ls")] + outs(O("181-09")), y=y, fs=32, lh=1.8)
o += [f'<div{rise(3)}>' + t2.html() + '</div>', t2.mark(4, 2, "639 MB", ZIP), t2.mark(4, 3, "396 MB", ZIP)]
o.append(caption(y + t2.h + 36, "둘 다 같은 0.6B 모델이고 압축만 달라요.", 4))
d.save("pull", o, "1강에서 쓴 ollama pull에 hf.co로 시작하는 이름을 넣었어요. 이번에는 GGUF 저장소라 받아져요. 639MB예요. 화면은 받은 뒤에 다시 쳐서 짧아요. ls를 보면 이름이 hf.co로 시작해요. 부를 때도 이 긴 이름을 그대로 적어요. 아래 396MB짜리는 같은 모델을 더 줄인 파일이고, unsloth라는 다른 사용자가 올렸어요. 둘을 나란히 써 보는 실습은 3강에서 해요." + RUNN)

R3 = O("181-03")
FIRST, LASTL = R3.split("\n")[0], R3.split("\n")[-1]
o = d.page("run", "3. 받아서 실행하기", "실행은 되는데, 라떼를 시간 이야기로 답했어요")
rows = [("cmd", f"ollama run {HF8} --think=false '라떼를 한 문장으로 소개해 주세요.'"), ("ai", FIRST), ("dim", f"… (생각 글 {len(R3.split(chr(10))) - 3}줄 줄였어요)"), ("ai", "</think>"), ("ai", LASTL)]
t = Term(96, 200, 1728, rows, fs=30, lh=1.7, sid="run")
o += [t.html(), t.mark(1, 0, "--think=false", USE)]
i = t.find("라테는")
o += [t.box(2, t.find("</think>"), "</think>", SIZE), t.rows_band(3, i, len(t.rows) - 1, ERR)]
y = 200 + t.h + 44
o.append(caption(y, "실행된 것과 일을 맡겨도 되는 것은 달라요. 까닭은 5파트에서 봐요.", 4, size=34))
d.save("run", o, "받은 모델에 라떼를 소개해 달라고 했어요. 명령은 끝까지 실행됐어요. 그런데 답을 읽어 보면 라테는 시각적으로 시간이 오래 지속되는 것을 나타내는 표현이라고 해요. 커피 이야기가 아니에요. 위쪽 영어 글은 답하기 전에 쓴 생각 글이에요. 생각을 끄는 --think=false를 붙였는데도 이 모델은 생각 글을 찍었어요. 가운데 줄은 화면에서 줄였어요. 받아지고 실행되는 것은 첫 관문일 뿐이에요. 쓸 만한지는 내 일의 질문을 직접 넣어 보고 정해요." + RUNN)

# ===== part 4
o = d.page("card", "4. 카드와 라이선스", "모델 카드에서는 이 여섯 줄을 찾아요")
C_ = [["올린 곳", "Qwen", "모델을 만든 팀이 직접 올렸나요"], ["원본", "Qwen/Qwen3-0.6B", "무엇을 바꾼 파일인가요"], ["하는 일", "text-generation", "글을 만드는 모델인가요"], ["파일", "Qwen3-0.6B-Q8_0.gguf · 639MB", "형식과 크기가 내 도구에 맞나요"],
      ["라이선스", "apache-2.0", "내 일에 써도 되나요"], ["접근", "동의 없이 받을 수 있음", "먼저 동의해야 하나요"]]
o.append(table(96, 196, 1728, [("찾을 것", 300), ("Qwen/Qwen3-0.6B-GGUF에서는", 760), ("왜 보나요", 668)], C_, fs=32, rowh=108, attrs=STAGGER(1, 80), colors={(3, 1): ZIP, (4, 1): OK}))
o.append(caption(950, "변환본 카드가 짧으면 원본 카드까지 열어 언어와 한계를 읽어요.", 2))
d.save("card", o, "모델 카드는 저장소 첫 화면의 소개 글이에요. 길어서 다 읽기 어려우니 여섯 가지를 찾아요. 가운데 칸은 방금 받은 저장소에서 실제로 읽은 값이에요. 누가 올렸는지, 원본이 무엇인지, 하는 일이 무엇인지 봐요. 파일은 Files and versions 칸에서 형식과 크기를 봐요. 라이선스는 이름 아래에 붙어 있어요. 마지막은 접근이에요. 먼저 동의해야 받을 수 있는 모델도 있어요. 카드는 올린 사람이 쓴 글이라 성능 자랑은 그대로 믿지 않고 직접 시험해요. 값은 2026년 12월 23일에 읽었어요.", part=("p4", "카드와 라이선스"))

L1 = O("181-01").split("\n")
o = d.page("show", "4. 카드와 라이선스", "받은 뒤에는 ollama show가 같은 것을 알려 줘요")
half = L1.index("  Parameters")
lic = L1.index("  License")
rows = [("cmd", f"ollama show {M}")] + [("out", l) for l in L1[:half - 1]] + [("dim", "… (Parameters 칸 줄였어요)")] + [("out", l) for l in L1[lic:]]
t = term("show", rows, y=190, fs=27, lh=1.38)
o.append(t.html())
for n, w_, c, tx in ((1, "4.0B", SIZE, "이름의 4b"), (2, "Q4_K_M", ZIP, "이름의 q4_K_M"), (3, "262144", SLATE, "한 번에 볼 수 있는 글의 길이. 3강"), (4, "completion", USE, "글을 써요"), (5, "Apache License", OK, "라이선스 원문의 첫 줄")):
    i = t.find(w_)
    o += [t.mark(n, i, w_, c), t.tag(n, i, tx, c)]
o.append(caption(190 + t.h + 20, "Capabilities에 vision이 있으면 사진도 받아요. 이 모델에는 없어요.", 6))
d.save("show", o, "ollama show는 받아 둔 모델의 정보를 보여 줘요. 1강부터 쓴 qwen3 4b예요. 이름에서 읽은 4b와 q4_K_M이 parameters와 quantization에 그대로 있어요. context length는 한 번에 볼 수 있는 글의 길이인데 3강에서 메모리와 함께 봐요. Capabilities는 이 모델이 할 수 있는 일이에요. completion은 글을 쓴다는 뜻이고, vision이 있으면 사진도 받아요. 여기 thinking이 보여도 이 판은 생각 글 없이 답해요. 이 칸은 모델 파일에 적힌 정보로 채워져서 실제 동작과 다를 수 있어요. 맨 아래는 라이선스예요. Parameters 칸은 화면에서 줄였어요." + RUNN)

o = d.page("lic", "4. 카드와 라이선스", "받을 수 있어도 일에 못 쓰는 모델이 있어요")
LI = [["Qwen3, Qwen3.5, gpt-oss", "Apache 2.0", "상업 이용을 허락해요. 라이선스 글을 함께 전해요"], ["EXAONE 4.5", "EXAONE 라이선스", "연구와 교육용이에요. 상업 이용을 금지해요"], ["Kanana 2 decide", "Kanana Open License", "내 서비스 운영은 돼요. API 재판매와 기기 탑재는 따로 계약해요"], ["d1-omni", "LFM 라이선스", "연 매출 1,000만 달러를 기준으로 상업 이용을 제한해요"]]
o.append(table(96, 200, 1728, [("모델", 440), ("라이선스", 400), ("읽은 내용", 888)], LI, fs=32, rowh=136, attrs=STAGGER(1, 100), colors={(0, 1): OK, (1, 1): ERR, (2, 1): SIZE, (3, 1): SIZE}))
y = 200 + table_h(LI, 136) + 40
o.append(caption(y, "EXAONE 4.5는 동의 단추 없이 받아지지만, 가게 일에는 쓸 수 없어요.", 2, color=ERR, size=34))
o.append(caption(y + 66, "2026-12-23에 읽은 내용이에요. 출시 전에는 원문을 다시 읽고 담당자에게 확인해요.", 2, color=GRAY, size=26))
d.save("lic", o, "가중치를 공개했다는 말과 마음대로 써도 된다는 말은 달라요. 네 가지를 나란히 놓았어요. Apache 2.0은 상업 이용을 허락해요. 대신 다른 사람에게 넘길 때 라이선스 글을 함께 전해요. EXAONE 4.5는 연구와 교육용이라 돈을 버는 일에는 쓰지 못해요. 동의 단추도 없이 받아져서 놓치기 쉬워요. Kanana는 내 서비스에 쓰는 것은 되지만 API로 되팔거나 기기에 넣어 제공하려면 따로 계약해야 해요. LFM은 회사 매출에 기준이 있어요. 여기서 법률 판단을 하는 것은 아니에요. 어디를 읽어야 하는지 배우는 거예요. 라이선스는 바뀔 수 있으니 출시 전에 원문을 다시 읽어요.")

o = d.page("gated", "4. 카드와 라이선스", "어떤 모델은 동의해야 받을 수 있어요")
G_ = [("1", "모델 페이지에 로그인해요", "Hugging Face 계정이 필요해요"), ("2", "조건을 읽고 접근을 신청해요", "이름과 이메일이 올린 쪽에 전해져요"), ("3", "허락을 받아요", "바로 되는 모델도, 사람이 확인하는 모델도 있어요")]
for k, (n, a_, b_) in enumerate(G_):
    y = 220 + k * 190
    o.append(f'<div{rise(k + 1)}>' + badge(96, y + 24, n, SIZE, None, 84) + p(f"position:absolute;left:230px;top:{y + 8}px;font-size:46px;font-weight:700;color:{INK};white-space:nowrap", a_)
             + p(f"position:absolute;left:230px;top:{y + 78}px;font-size:32px;color:{SUB};white-space:nowrap", b_) + '</div>')
o.append(caption(820, "이런 모델을 gated 모델이라고 해요. 오늘 실습에는 동의가 필요 없는 모델만 써요.", 4))
d.save("gated", o, "모델 페이지를 열었는데 파일 대신 접근을 신청하라는 안내가 나올 때가 있어요. gated 모델이에요. 문을 달아 두었다는 뜻이에요. 로그인하고 조건을 읽은 뒤 신청하면 이름과 이메일 같은 연락처가 올린 쪽에 전해져요. 신청하자마자 허락되는 모델도 있고 사람이 하나씩 확인하는 모델도 있어요. 회사 일이라면 어떤 계정으로 동의할지 먼저 정해요. 오늘은 읽기만 하고, 실습은 동의가 필요 없는 모델로 해요. 동의 없이 받으면 어떤 오류가 나는지는 다음 파트에서 봐요.")

# ===== part 5
o = d.page("e_tag", "5. 오류와 함정", "not a valid quantization scheme은 그 압축이 없다는 말이에요")
t = Term(96, 200, 1728, [("cmd", "ollama pull hf.co/Qwen/Qwen3-0.6B-GGUF:Q9_9"), ("err", O("181-06"))], fs=34, lh=1.8, sid="e_tag")
o += [t.html(), t.box(1, 0, "Q9_9", ERR), t.mark(2, t.find("not a valid"), "not a valid", ERR)]
y = 200 + t.h + 46
o.append(caption(y, "저장소마다 올라온 파일이 달라요. 파일 목록을 열어 이름을 옮겨 적어요.", 3))
o.append(table(96, y + 70, 1728, [("저장소", 700), ("2026-12-23에 든 GGUF", 1028)], [["Qwen/Qwen3-0.6B-GGUF", "Q8_0 한 개"], ["unsloth/Qwen3-0.6B-GGUF", "가장 작은 IQ1_S부터 가장 큰 BF16까지 스물여섯 개"]], fs=32, rowh=96, attrs=STAGGER(4), mono_cols=(0,)))
d.save("e_tag", o, "압축 이름을 없는 것으로 적어 봤어요. 태그가 올바른 압축 이름이 아니라고 해요. 여기서 태그는 쌍점 뒤에 적은 말이에요. 오타일 때도 이 오류를 만나요. 저장소마다 올라온 파일이 달라서, Qwen이 올린 저장소에는 Q8_0 하나만 있고 unsloth가 올린 저장소에는 스물여섯 개가 있어요. 모델 페이지의 Files and versions에서 파일 이름을 보고 그 안의 압축 이름을 그대로 옮겨 적어요." + RUNN, part=("p5", "오류와 함정"))

o = d.page("e_gated", "5. 오류와 함정", "동의가 필요한 저장소는 엉뚱해 보이는 오류로 막히기도 해요")
t = Term(96, 200, 1728, [("cmd", "ollama pull hf.co/google/gemma-3-1b-it-qat-q4_0-gguf"), ("err", O("181-08"))], fs=34, lh=1.8, sid="e_gated")
o += [t.html(), t.under(1, 0, "google/gemma-3-1b-it-qat-q4_0-gguf", SIZE), t.mark(2, t.find("does not match"), "does not match", ERR)]
y = 200 + t.h + 56
o.append(caption(y, "이 저장소는 GGUF이지만 동의가 필요해요. 메시지에는 동의 이야기가 없어요.", 3, size=34))
o.append(caption(y + 76, "GGUF가 맞는데 안 받아지면 모델 페이지를 열어 접근 신청 안내가 있는지 봐요.", 4, color=WHO, size=34))
d.save("e_gated", o, "구글이 올린 Gemma 3 저장소를 로그인하지 않은 채 받아 봤어요. 이름에 gguf가 있으니 형식은 맞아요. 그런데 huggingface.co와 hf.co가 다르다는 알기 어려운 오류가 나왔어요. 모델 페이지를 열어 보면 조건에 동의하고 허락을 받아야 하는 저장소예요. 이 메시지가 왜 이런 문장으로 나오는지는 확인하지 못했어요. Ollama 0.40.25에서 본 그대로 옮겼고, 버전이 바뀌면 다른 문장이 나올 수 있어요. 할 일은 같아요. 형식이 맞는데 안 받아지면 모델 페이지를 열어 봐요." + RUNN)

o = d.page("trap", "5. 오류와 함정", "639MB 모델은 라떼를 모르고도 매끄럽게 답해요")
t = Term(96, 200, 1728, [("you", "라떼를 한 문장으로 소개해 주세요."), ("ai", LASTL)], fs=38, lh=1.8, title="질문과 0.6B 모델의 답", sid="trap")
o += [t.html(), t.ring(1, t.find("시간이 오래"), "시간이 오래 지속되는 것", ERR)]
y = 200 + t.h + 56
o.append(caption(y, "생각 글을 보면 라떼를 영어 낱말 late(늦은)로 읽었어요.", 2, size=36))
o.append(caption(y + 80, "작으면 빨리 받고 메모리도 적게 써요. 그 대신 모르는 말이 많아져요.", 3, size=36))
o.append(caption(y + 160, "내 일에서 쓰는 질문 세 개를 꼭 넣어 보고 정해요.", 4, size=36, color=WHO))
d.save("trap", o, "3파트에서 받은 답을 다시 읽어요. 라테는 시간이 오래 지속되는 것을 나타내는 표현이라고 해요. 문장은 그럴듯해서 라떼를 모르는 사람은 믿을 수도 있어요. 앞에 찍힌 생각 글을 보면 이 모델은 라떼를 영어 late로 읽고 있었어요. 0.6B는 아주 작은 모델이라 한국어 낱말을 놓치는 일이 있어요. 작은 모델이 늘 나쁜 것은 아니에요. 내 일에 맞는지가 문제예요. 받자마자 내 일에서 실제로 나올 질문 세 개를 넣어 보고, 엉뚱하면 한 단계 큰 모델로 올라가요." + RUNN)

# ===== part 6
def job(sid, title, facts, pick, color, whyline, note, part=None):
    o = d.page(sid, "6. 실제 상황", title)
    o.append(table(96, 200, 1100, [("읽을 것", 260), ("읽은 내용", 840)], facts, fs=32, rowh=124, attrs=STAGGER(1, 90)))
    o.append(f'<div{rise(2)}>' + nbox(1260, 260, 564, 230, pick, color, fs=46, mono=False) + '</div>')
    o.append(p(f"position:absolute;left:1260px;top:520px;width:564px;font-size:32px;line-height:1.5;font-weight:700;color:{INK};word-break:keep-all", whyline, rise(3)))
    d.save(sid, o, note, part=part)


job("j_shop", "가게 안내문을 쓸 모델은 라이선스부터 걸러요", [["이름", "후보 둘. EXAONE 4.5 33B, qwen3 4b instruct"], ["형식", "qwen3는 Ollama 라이브러리에 있어요"], ["카드", "qwen3 4b는 2.5GB, 글을 써요"], ["라이선스", "EXAONE은 상업 이용 금지, qwen3는 Apache 2.0"]], "qwen3 4b", OK, "가게 일은 상업 이용이라 EXAONE이 먼저 빠졌어요.",
    "첫 번째 일이에요. 가게 안내문을 써 줄 모델을 골라요. 후보가 둘 있었는데 라이선스에서 하나가 바로 빠졌어요. EXAONE 4.5는 연구와 교육용이라 가게 일에 쓸 수 없어요. 원본 파일도 두 개를 더하면 68GB가 넘어서 노트북에는 크기부터 안 맞아요. 남은 qwen3 4b는 Apache 2.0이고 Ollama 라이브러리에 있어 바로 받을 수 있어요. 순서대로 읽으면 몇십 GB를 받기 전에 걸러져요.", part=("p6", "실제 상황"))
job("j_friend", "추천받은 저장소는 올린 사람과 원본부터 봐요", [["이름", "처음 보는 사용자가 올린 GGUF"], ["형식", "GGUF가 있어요"], ["카드", "원본이 무엇인지 안 적혀 있어요"], ["라이선스", "칸이 비어 있어요"]], "받지 않기", ERR, "원본과 라이선스를 모르면 일에 쓰지 않아요. 만든 팀이 올린 저장소를 찾아요.",
    "두 번째는 지인이 좋다며 주소를 보내 준 상황이에요. 연습하려고 지은 예예요. GGUF라서 받아지기는 해요. 그런데 카드에 무엇을 바꾼 모델인지, 라이선스가 무엇인지 적혀 있지 않아요. 원본을 모르면 써도 되는지 판단할 수 없어요. 이럴 때는 모델을 만든 팀이 직접 올린 저장소나, 원본을 밝혀 둔 변환본을 찾아요. 누구나 올릴 수 있는 곳이라 인기 숫자만 보고 고르지 않아요.")
job("j_mac", "맥북에서만 쓸 거라면 MLX 파일도 후보예요", [["이름", "Qwen3-0.6B-4bit"], ["형식", "MLX. safetensors 파일로 들어 있어요"], ["카드", "원본 Qwen/Qwen3-0.6B, 335MB"], ["라이선스", "Apache 2.0"]], "도구부터 정하기", SIZE, "Windows 동료와 함께 쓰면 GGUF가 편해요. 도구 비교는 4강에서 해요.",
    "세 번째는 Apple Silicon Mac 사용자예요. MLX로 바꾼 저장소가 눈에 띄어요. MLX는 맥에서 쓰는 형식이라 Windows 컴퓨터에서는 못 써요. 파일 확장자가 safetensors라 원본과 헷갈리기도 해요. 저장소 이름이나 카드에서 MLX인지 확인해요. 팀에 Windows를 쓰는 사람이 있으면 GGUF로 맞추는 쪽이 편해요. 어떤 도구로 실행할지 정한 다음 형식을 고르면 돼요. 도구를 비교하는 일은 4강에서 해요.")

d.trouble([["Repository is not GGUF or is not …", "원본(safetensors) 저장소예요", "이름에 GGUF가 붙은 저장소를 찾아요"],
           ["not a valid quantization scheme", "쌍점 뒤 압축 이름이 없어요", "Files and versions의 파일 이름을 옮겨요"],
           ["realm host … does not match …", "동의가 필요한 저장소에서 나왔어요", "모델 페이지에서 접근 안내를 봐요"],
           ["… file does not exist", "Ollama 라이브러리에 그 이름이 없어요", "hf.co/부터 적었는지 봐요"],
           ["답 앞에 긴 영어 글이 나와요", "답하기 전에 쓴 생각 글이에요", "instruct 판을 골라요"],
           ["답이 엉뚱해요", "모델이 너무 작을 수 있어요", "한 단계 큰 모델로 같은 질문을 해요"]],
          "오늘 만난 오류를 메시지로 찾는 표예요. 맨 위 세 줄은 모두 hf.co 이름을 받을 때 나와요. 형식, 압축 이름, 접근 동의 순서로 확인하면 돼요. 넷째 줄은 1강에서도 봤어요. hf.co를 빼고 적으면 Ollama 라이브러리에서 찾다가 이 오류가 나요. 아래 두 줄은 오류 없이 답이 이상할 때예요.", fs=26, rowh=104)
d.recap([("이름에서 크기를 볼 때", "4b", "숫자(파라미터) 약 40억 개", SIZE), ("부탁을 잘 따르는 판을 고를 때", "instruct", "it, chat도 같은 뜻으로 써요", USE), ("파일을 줄인 정도를 볼 때", "Q4_K_M, Q8_0", "숫자가 작으면 파일이 작아요", ZIP),
         ("Hugging Face 모델을 받을 때", "hf.co/…", "ollama pull hf.co/사용자/저장소:압축", WHO), ("받은 모델을 확인할 때", "ollama show", "ollama show 모델이름", WHO), ("라이선스 원문을 볼 때", "--license", "ollama show 모델이름 --license", OK)],
        "2.5GB 파일이 메모리를 41GB나 쓴 까닭을 셈하고, 내 컴퓨터에 맞는 크기를 골라요.",
        "오늘 배운 것을 언제 쓰는지로 모았어요. 이름에서 크기, 쓰임, 압축을 읽어요. Hugging Face의 GGUF는 hf.co 이름으로 받아요. 받은 뒤에는 ollama show로 확인하고, --license를 붙이면 라이선스 원문을 볼 수 있어요. 다음 강의는 크기예요. 파일은 2.5GB인데 메모리를 41GB 넘게 쓴 일이 있었어요. 왜 그런지 직접 셈해요.")
d.cheatsheet("모델 찾아 받기", ("받기 전에 읽을 것", USE, [("4B, 0.6B", "파라미터 개수. 클수록 메모리를 많이 써요"), ("instruct, it", "부탁을 따르게 다듬은 판"), ("Q4_K_M, Q8_0", "압축. 숫자가 작으면 파일이 작아요"), ("GGUF", "Ollama가 받아 쓰는 형식"), ("safetensors", "원본 형식. MLX 파일도 이 확장자를 써요"), ("원본", "무엇을 바꾼 모델인지"), ("라이선스", "내 일에 써도 되는지"), ("gated", "동의하고 허락받아야 받아요")]),
             ("명령", WHO, [("ollama pull hf.co/…", "사용자/저장소:압축까지 적어요"), ("ollama run hf.co/…", "받을 때와 같은 이름으로 불러요"), ("ollama show 이름", "크기, 압축, 할 수 있는 일"), ("… show 이름 --license", "라이선스 원문"), ("ollama ls", "받아 둔 이름을 복사해요"), ("ollama rm 이름", "안 쓰는 모델을 지워요")]),
             "한 장 요약이에요. 왼쪽은 받기 전에 읽을 것, 오른쪽은 명령이에요. 새 모델을 볼 때 왼쪽 목록을 위에서부터 확인해요. 시험만 해 본 모델은 ollama rm으로 지워서 디스크를 비워요.", kw=(270, 350))

ORDER = ["cover", "toc", "stuck", "map", "order", "pieces", "words", "format", "hfname", "pull", "run", "card", "show", "lic", "gated", "e_tag", "e_gated", "trap", "j_shop", "j_friend", "j_mac", "trouble", "recap", "cheatsheet"]
d.sections["p3"] = {"description": "받아서 실행하기", "start": "hfname"}
d.finish(ORDER, [("Search", TEAL, "들어가기", "stuck", "order"), ("Key", PUR, "이름과 형식 읽기", "pieces", "format"), ("Tool", BL, "받아서 실행하기", "hfname", "run"), ("Lock", OR, "카드와 라이선스", "card", "gated"), ("Warning", RED, "오류와 함정", "e_tag", "trap"), ("Settings", GR, "실제 상황", "j_shop", "j_mac")],
         "오늘은 여섯 파트예요. Hugging Face에서 본 이름을 그대로 넣었다가 막히는 장면으로 시작해요. 긴 이름과 파일 형식을 읽은 다음, GGUF 저장소에서 모델을 받아 실행해요. 모델 카드와 라이선스를 읽고, 자주 나는 오류를 봐요. 마지막에는 모델을 고르는 일 세 가지를 풀어요.")
