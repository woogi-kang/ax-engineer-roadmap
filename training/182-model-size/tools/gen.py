"""Generates every slide of "내 컴퓨터에 맞는 크기" (로컬 LLM 시작하기 3강) and slides/deck.json.

Story: a 2.5GB file took 41.5GB of memory. Part 1 shows that scene and splits memory into weights and context. Part 2
computes the context part by hand and with memory.py, then checks it against two real ollama ps lines. Part 3 changes
num_ctx in the chat screen. Part 4 compares Q4 and Q8 files. Part 5 picks a size for my computer (what to look at, a
table from the same sum, MoE names, --verbose). Part 6 puts it to work: two tiny models get the closed day wrong, the
CPU/GPU split and two real jobs.

Every terminal line is real (tools/gen_responses.py). 182-02~04 and 09 ran on an M1 Max 64GB (Ollama 0.40.25,
2026-12-23); 182-05~08, 10 and 11 on a 4-CPU Linux server without a GPU (Ollama 0.40.26, 2027-01-02). The 41.5GB line is
the size /api/ps reported on the Mac with the default context (scope/180-187-local-llm.md).

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide; words sit on the object as tags; one
caption line. One color a role: weights teal, context orange, done green, errors red, other models purple.
Usage: python3 tools/gen.py slides
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "내 컴퓨터에 맞는 크기", subject="로컬 LLM 시작하기", n=3, created="2026-12-23T06:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
WT, CTX, ERR, MOE, OK = TEAL, OR, RED, PUR, GR
M = "qwen3:4b-instruct-2507-q4_K_M"
RUNN = " 오늘 메모리를 보여 주는 화면은 메모리가 64GB인 Mac에서, 속도와 답을 비교하는 화면은 GPU가 없는 리눅스 서버에서 실행했어요. 여러분 컴퓨터에서는 숫자가 다르게 나와요."
SRC = open(os.path.join(HERE, "..", "src", "memory.py"), encoding="utf-8").read().rstrip("\n")
CONST = SRC[SRC.index("LAYERS"):SRC.index("\n\n\ndef")]
FUNC = SRC[SRC.index("def context_gb"):SRC.index("\n\n\nfor")]
LOOP = SRC[SRC.index("for tokens"):]


def term(sid, rows, y=200, fs=30, title="터미널", lh=1.6, x=96, w=1728):
    return Term(x, y, w, rows, fs=fit_fs(rows, w, fs), title=title, sid=sid, lh=lh)


def ps(sid, key, y, fs=30, title="터미널"):
    return term(sid, [("cmd", "ollama ps")] + [("out", l) for l in O(key).split("\n")], y=y, fs=fs, title=title, lh=1.7)


def split_bar(x, y, h, weights, ctx, scale, order=None, attrs=""):
    """Weights and context side by side, to scale."""
    a, b = weights * scale, max(ctx * scale, 6)
    at = (WIPE(order) if order else "") + attrs
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:{a:.0f}px;height:{h}px;background:{WT};border-radius:8px 0 0 8px"></div>'
            f'<div{at} style="position:absolute;left:{x + a:.0f}px;top:{y}px;width:{b:.0f}px;height:{h}px;background:{CTX};border-radius:0 8px 8px 0"></div>')


def txt(x, y, w, text, size=30, color=INK, bold=False, at="", align="left"):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;line-height:1.45;font-weight:{700 if bold else 400};color:{color};text-align:{align};word-break:keep-all", text, at)


# ===== cover
art = [p("position:absolute;left:1130px;top:560px;width:120px;height:120px;border-radius:14px;background:#5FD3D9", "", rise(1)),
       p("position:absolute;left:1070px;top:700px;width:240px;text-align:center;font-size:32px;font-weight:700;color:#5FD3D9", "파일 2.5GB", rise(1)),
       p("position:absolute;left:1360px;top:260px;width:420px;height:420px;border-radius:20px;background:#F2B66D", "", rise(2)),
       p("position:absolute;left:1360px;top:700px;width:420px;text-align:center;font-size:32px;font-weight:700;color:#F2B66D", "메모리 41.5GB", rise(2))]
d.cover(["내 컴퓨터에", "맞는 크기"], ["모델이 쓸 메모리를 계산하고", "내 컴퓨터에 맞게 줄여요"], art,
        "지난 강의에서는 모델의 이름을 읽고 파일을 내려받았어요. 오늘은 그 모델이 내 컴퓨터의 메모리에 들어가는지 확인해요. 오른쪽 그림은 실제로 있었던 일이에요. 파일은 2.5GB인데 실행해 보니 메모리를 41.5GB나 썼어요. 어디에 그렇게 많이 썼는지 곱셈으로 계산해 보고, 모델이 한 번에 읽을 글의 길이와 파일의 압축 방식을 내 컴퓨터에 맞게 정해요.")

# ===== part 1
o = d.page("big41", "1. 들어가기", "파일은 2.5GB인데 메모리를 41.5GB 썼어요")
o.append(bar(400, 230, 2.5 * 28, 120, WT, None, label_="받은 파일", value="2.5GB", fs=36))
o.append(bar(400, 400, 41.5 * 28, 120, CTX, 1, label_="쓴 메모리", value="41.5GB", fs=36))
c = Code(96, 590, 1728, '{\n  "name": "qwen3:4b-instruct-2507-q4_K_M",\n  "size": 41484728401,\n  "context_length": 262144\n}', title="Ollama 서버의 응답 (/api/ps에서 세 항목만)", lang="json", fs=32, sid="big41")
o += [f'<div{rise(2)}>' + c.html() + '</div>', c.mark(3, c.find("size"), "41484728401", CTX), c.mark(4, c.find("context_length"), "262144", CTX), c.tag(4, c.find("context_length"), "메모리가 커진 원인이에요", CTX)]
d.save("big41", o, "쇼핑몰의 상품 사진을 편집하던 직원이 문의 답변을 써 보려고 모델을 켰는데, 그때부터 사진 편집 프로그램이 자주 멈췄다고 해 볼게요. 받은 파일이 2.5GB라서 모델이 원인이라고는 생각하지 못했어요. 그런데 확인해 보니 모델이 메모리를 41.5GB나 쓰고 있었어요. 직원 이야기는 지어냈지만, 숫자는 강사의 Mac에서 나온 값이에요. 아래는 Ollama 서버의 응답에서 세 항목만 옮긴 거예요. size에는 모델이 쓰는 메모리가 바이트로 적혀 있어요. 읽어 보면 약 41.5GB예요. 메모리가 이렇게 커진 원인은 그 아래의 context_length이고, 이 값을 줄이면 메모리도 줄어요." + RUNN, part=("p1", "들어가기"))

o = d.page("two", "1. 들어가기", "메모리에는 가중치와 컨텍스트가 함께 올라가요")
o.append(nbox(96, 250, 800, 300, "가중치", WT, "", order=1, fs=56, mono=False))
o.append(nbox(1024, 250, 800, 300, "컨텍스트", CTX, "", order=2, fs=56, mono=False))
o.append(p(f"position:absolute;left:896px;top:355px;width:128px;text-align:center;font-size:72px;font-weight:900;color:{INK}", "+"))
o.append(txt(96, 465, 800, "모델 파일에 들어 있는 숫자예요", 32, SUB, False, fade(1), "center"))
o.append(txt(1024, 465, 800, "읽은 글을 계산한 결과예요", 32, SUB, False, fade(2), "center"))
o.append(txt(96, 580, 800, "파일 크기와 비슷해요. 모델을 바꿔야 달라져요.", 32, WT, True, fade(1), "center"))
o.append(txt(1024, 580, 800, "컨텍스트 길이에 비례해요. 내가 정할 수 있어요.", 32, CTX, True, fade(2), "center"))
o.append(caption(730, "토큰은 글을 잘게 나눈 조각, 컨텍스트 길이는 한 번에 볼 수 있는 토큰 수예요.", 3, size=34))
o.append(caption(800, "글을 토큰으로 나누는 방법은 LLM API와 프롬프팅 1강에서 배워요.", 3, color=GRAY, size=28))
d.save("two", o, "모델이 쓰는 메모리는 가중치와 컨텍스트로 나눠서 계산해요. 왼쪽 가중치는 모델을 학습시켜서 얻은 숫자예요. 모델 파일에 들어 있고, 메모리에도 파일 크기와 비슷하게 올라가요. 오른쪽은 모델이 읽은 글, 그러니까 컨텍스트를 계산한 결과예요. 모델은 글을 토큰이라는 조각으로 나눠 읽고, 토큰마다 계산한 값을 저장했다가 다음 토큰을 만들 때 다시 써요. 앞 장에서는 이 공간을 262,144토큰만큼 잡아 뒀어요. 가중치를 줄이려면 모델을 바꿔야 하지만, 컨텍스트 길이는 설정만 바꾸면 돼요.")

# ===== part 2
o = d.page("one_token", "2. 컨텍스트가 쓰는 메모리", "토큰 하나에 147,456바이트가 필요해요")
FX = [("36", "층 수"), ("8", "층마다 묶음"), ("128", "묶음의 숫자"), ("2", "키와 값"), ("2", "숫자 하나의 바이트")]
for k, (n_, s_) in enumerate(FX):
    x = 96 + k * 360
    o.append(f'<div{rise(1)}{DELAY(k * 120)}>' + p(f"position:absolute;left:{x}px;top:260px;width:288px;height:190px;box-sizing:border-box;border-radius:16px;border:4px solid {CTX};background:#FFFFFF;font-family:{MONO};font-size:80px;font-weight:700;line-height:182px;text-align:center;color:{CTX}", n_)
             + p(f"position:absolute;left:{x - 20}px;top:468px;width:328px;font-size:30px;font-weight:700;text-align:center;color:{SUB}", s_) + '</div>')
    if k < 4:
        o.append(p(f"position:absolute;left:{x + 288}px;top:310px;width:72px;text-align:center;font-size:56px;font-weight:700;color:{GRAY}", "×"))
o.append(p(f"position:absolute;left:96px;top:590px;width:1728px;text-align:center;font-family:{MONO};font-size:72px;font-weight:700;color:{INK}", "= 147,456바이트", rise(2)))
o.append(caption(750, "4,096토큰이면 0.6GB, 262,144토큰이면 38.7GB예요. 가중치는 2.5GB 그대로예요.", 3, size=34))
o.append(caption(820, "다섯 숫자는 모델마다 달라요. 토큰 수에 비례한다는 것만 기억하면 돼요.", 3, color=GRAY, size=28))
d.save("one_token", o, "토큰 하나가 쓰는 메모리는 곱셈으로 구해요. 모델은 비슷한 계산을 여러 단계로 이어서 하고, 이 단계 하나를 층이라고 해요. qwen3 4b에는 층이 36개 있어요. 층마다 묶음 8개를 저장하고, 묶음 하나에는 숫자가 128개 들어 있어요. 키와 값이라는 두 종류를 저장하니 2를 곱하고, 숫자 하나가 2바이트라서 2를 한 번 더 곱해요. 모두 곱하면 147,456바이트, 약 0.15MB예요. 하나는 작지만 26만 토큰이 모이면 38.7GB가 돼요. 층 수와 묶음 수는 모델마다 달라서 외울 필요는 없어요. 컨텍스트 길이를 두 배로 늘리면 이 메모리도 두 배가 된다는 것만 기억해요.", part=("p2", "컨텍스트가 쓰는 메모리"))

o = d.page("code_fn", "2. 컨텍스트가 쓰는 메모리", "같은 곱셈을 파이썬 함수로 적어요")
c = Code(96, 200, 1728, CONST + "\n\n\n" + FUNC, title="memory.py · 앞부분", fs=30, sid="code_fn", path="~/local-llm", lh=1.6)
o.append(c.html())
o.append(c.band(1, c.find("LAYERS"), c.find("BYTES"), CTX, 0.18))
o.append(c.mark(2, c.find("WEIGHTS_GB"), "2.5", WT))
o.append(c.mark(3, c.find("return tokens"), "tokens", CTX))
o.append(caption(200 + c.h + 34, "1_000_000_000으로 나눠 바이트를 GB로 바꿔요. 밑줄은 자릿수를 읽기 쉽게 하려고 넣어요.", 4))
d.save("code_fn", o, "앞 장의 곱셈을 파이썬 함수로 옮겼어요. 위의 네 줄은 앞에서 곱한 이 모델의 값이고, WEIGHTS_GB에는 ollama ls에 나온 파일 크기를 적었어요. context_gb에 토큰 수를 넣으면 필요한 메모리를 GB로 반환해요. 마지막에 10억으로 나눠야 바이트가 GB로 바뀌어요. 숫자 사이의 밑줄은 읽기 쉽게 넣은 것이라 계산에는 영향이 없어요. 전체 코드는 이 강의 폴더의 src/memory.py에 있어요.")

o = d.page("code_run", "2. 컨텍스트가 쓰는 메모리", "262,144토큰이면 41.2GB가 필요해요")
c = Code(96, 196, 1728, LOOP, title="memory.py · 뒷부분", fs=24, sid="code_run", path="~/local-llm")
rows = [("cmd", "uv run memory.py")] + [("out", l) for l in O("182-01").split("\n")]
t = term("code_run", rows, y=196 + c.h + 26, fs=30, lh=1.7)
o += [c.html(), t.html()]
o += [t.mark(1, 1, "3.1GB", OK), t.mark(2, 4, "38.7GB", CTX), t.box(3, 4, "41.2GB", ERR)]
o.append(caption(196 + c.h + 26 + t.h + 36, "처음에 본 41.5GB와 비슷해요. 그중 38.7GB를 컨텍스트가 썼어요.", 4))
d.save("code_run", o, "토큰 수 네 가지를 넣어서 실행했어요. 4,096토큰이면 가중치까지 더해도 3.1GB예요. 262,144토큰이면 컨텍스트만 38.7GB이고, 가중치를 더하면 41.2GB가 돼요. 처음에 본 41.5GB와 비슷해요. 파일이 2.5GB인데도 메모리를 그렇게 많이 쓴 것은 컨텍스트 길이가 너무 길었기 때문이에요. 답을 만드는 동안 따로 쓰는 메모리가 있어서 실제 값은 계산보다 조금 커요. 실행하기 전에는 이 계산으로 짐작하고, 실행한 뒤에는 ollama ps로 정확한 값을 확인해요.")

o = d.page("ps_two", "2. 컨텍스트가 쓰는 메모리", "컨텍스트를 네 배로 늘리니 3.2GB가 5.0GB가 됐어요")
t1 = ps("ps_two", "182-02", 200, title="Mac · 4,096토큰으로 실행했을 때")
y2 = 200 + t1.h + 30
t2 = ps("ps_two", "182-03", y2, title="Mac · 16,384토큰으로 실행했을 때")
o += [t1.html(), t2.html(), t1.mark(1, 2, "3.2 GB", OK), t1.box(1, 2, "4096", CTX), t2.mark(2, 2, "5.0 GB", CTX), t2.box(2, 2, "16384", CTX)]
y3 = y2 + t2.h + 44
for k, (lab, ctx, tot) in enumerate((("4,096토큰", 0.6, "계산 3.1GB, 실제 3.2GB"), ("16,384토큰", 2.4, "계산 4.9GB, 실제 5.0GB"))):
    y = y3 + k * 92
    o.append(txt(96, y + 6, 224, lab, 30, INK, True))
    o.append(split_bar(330, y, 60, 2.5, ctx, 170, 3))
    o.append(txt(330 + (2.5 + ctx) * 170 + 30, y + 6, 560, tot, 30, INK, True, fade(3)))
o.append(txt(330, y3 + 184, 425, "가중치 2.5GB는 그대로", 28, WT, True, fade(3)))
d.save("ps_two", o, "계산이 맞는지 보려고 같은 컴퓨터에서 같은 모델을 컨텍스트 길이만 바꿔 두 번 실행했어요. 4,096토큰일 때는 SIZE가 3.2GB, 16,384토큰일 때는 5.0GB예요. 계산한 값은 3.1GB와 4.9GB였으니 0.1GB씩 차이가 나요. 아래 막대에서 청록색 가중치는 그대로이고 주황색 컨텍스트만 길어졌어요. 지금 쓰는 컨텍스트 길이는 ollama ps의 CONTEXT에 나와요. 메모리를 예상보다 많이 쓰면 이 값부터 확인해요.")

# ===== part 3
o = d.page("default", "3. num_ctx 바꾸기", "정하지 않으면 GPU 메모리에 따라 기본값이 달라요")
o.append(table(96, 210, 1728, [("GPU 메모리", 640), ("기본 컨텍스트 길이", 500), ("qwen3 4b에 필요한 메모리", 588)],
               [["24GiB보다 적음", "4k (4,096토큰)", "3.1GB"], ["24GiB부터 48GiB까지", "32k (32,768토큰)", "7.3GB"], ["48GiB 이상", "256k (262,144토큰)", "41.2GB"]],
               fs=38, rowh=122, attrs=STAGGER(1, 90), colors={(0, 2): OK, (1, 2): CTX, (2, 2): ERR}))
o.append(caption(750, "같은 모델을 실행해도 동료의 컴퓨터와 ollama ps의 숫자가 다를 수 있어요.", 2, size=34))
o.append(caption(820, "Apple Silicon Mac은 GPU와 CPU가 메모리를 나눠 써서, 메모리가 크면 기본값도 길어요.", 2, color=GRAY, size=28))
d.save("default", o, "컨텍스트 길이를 정하지 않으면 Ollama가 GPU 메모리를 보고 기본값을 골라요. 24GiB보다 적으면 4k, 48GiB 이상이면 256k예요. GiB는 GB보다 7%쯤 큰 단위예요. 강사의 Mac은 메모리가 64GB라서 기본값이 256k로 정해졌고, 그래서 41.5GB를 썼어요. 그래픽 카드가 없거나 메모리가 작은 노트북이라면 첫 줄에 해당해요. 오른쪽 열은 앞에서 만든 memory.py로 계산했어요. 이 기준은 Ollama 문서에서 옮겼는데, 버전에 따라 바뀔 수 있어요. 내 컴퓨터의 값은 ollama ps의 CONTEXT에서 확인해요.", part=("p3", "num_ctx 바꾸기"))

o = d.page("set_ctx", "3. num_ctx 바꾸기", "대화 화면에서 /set parameter num_ctx로 바꿔요")
L4 = O("182-04").split("\n")
rows = [("cmd", f"ollama run {M}")] + [(("cmd2" if l.startswith(">>>") else "out"), l) for l in L4]
t = term("set_ctx", rows, fs=27, lh=1.5)
o += [t.html(), t.mark(1, t.find("/set parameter"), "/set parameter num_ctx 8192", CTX), t.box(2, t.find("Set parameter"), "Set parameter 'num_ctx' to '8192'", OK),
      t.under(3, t.find("/show parameters"), "/show parameters", WT), t.rows_band(4, t.find("User defined"), t.find("User defined") + 1, CTX)]
o.append(why("기본값이 컴퓨터마다 달라서, 내 메모리에 맞는 길이를 직접 정해요", 5))
d.save("set_ctx", o, "질문 없이 ollama run과 모델 이름까지만 입력하면 대화 화면이 열려요. 여기서는 슬래시로 시작하는 명령으로 설정을 바꿔요. /set parameter num_ctx 8192를 입력하면 컨텍스트 길이가 8,192토큰으로 정해지고, 바로 아래에 바뀌었다는 메시지가 나와요. /show parameters를 입력하면 설정이 두 묶음으로 나와요. 위는 모델에 처음부터 들어 있던 값이고, 아래의 User defined가 내가 바꾼 값이에요. temperature 같은 다른 설정은 뒤에서 배우니 지금은 넘어가요. /bye로 나가면 바꾼 설정은 사라져요. 설정을 저장하는 방법은 다음 강의에서 배워요.")

o = d.page("after", "3. num_ctx 바꾸기", "8,192토큰으로 바꾸고 질문하면 3.9GB예요")
t = ps("after", "182-09", 200, title="Mac · 8,192토큰으로 바꾸고 한 번 질문한 뒤")
o += [t.html(), t.box(1, 2, "8192", CTX), t.mark(2, 2, "3.9 GB", CTX)]
yb = 200 + t.h + 70
for k, (lab, ctx, real) in enumerate((("4,096토큰", 0.6, "3.2GB"), ("8,192토큰", 1.2, "3.9GB"), ("16,384토큰", 2.4, "5.0GB"))):
    y = yb + k * 110
    c_ = INK if k == 1 else GRAY
    o.append(txt(96, y + 12, 224, lab, 32, c_, True))
    o.append(split_bar(330, y, 72, 2.5, ctx, 210, 3))
    o.append(txt(330 + (2.5 + ctx) * 210 + 30, y + 10, 300, real, 34, c_, True, fade(3)))
o.append(caption(yb + 360, "새 설정은 다음 질문부터 적용돼요. 질문하기 전에 확인하면 예전 값이 나와요.", 4))
d.save("after", o, "8,192토큰으로 바꾸고 안녕이라고 한 번 질문한 다음 ollama ps를 실행했어요. CONTEXT는 8192이고 SIZE는 3.9GB예요. memory.py로 계산하면 3.7GB예요. 여기서는 확인하는 순서가 중요해요. 설정만 바꾸면 모델은 아직 예전 길이로 메모리에 올라가 있고, 다음 질문을 받을 때 새 길이로 다시 올라가요. 그래서 한 번 질문한 뒤에 확인해요. 막대 오른쪽에는 ollama ps에 나온 값을 적었어요.")

o = d.page("long", "3. num_ctx 바꾸기", "컨텍스트가 모자라면 앞부분이 빠지거나 오류가 나요")
o.append(txt(96, 200, 1728, "앞에서 나눈 대화, 붙여 넣은 글, 질문, 답이 모두 컨텍스트에 들어가요.", 34, INK, True))
SEG = [("오래된 대화", 300, GRAY), ("붙여 넣은 글", 860, SLATE), ("질문", 200, BL), ("답", 360, WT)]
x = 96
for s_, w_, c_ in SEG:
    o.append(f'<div{rise(1)} style="position:absolute;left:{x}px;top:310px;width:{w_ - 8}px;height:130px;border-radius:12px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:34px;font-weight:700;color:#FFFFFF;white-space:nowrap", s_) + '</div>')
    x += w_
o.append(outline(2, 382, 290, 1440, 170, CTX, 7, 14))
o.append(txt(382, 474, 1440, "컨텍스트 길이", 32, CTX, True, fade(2), "center"))
o.append(txt(96, 474, 284, "빠진 부분", 32, ERR, True, fade(2), "center"))
o.append(table(96, 560, 1728, [("길이를 넘긴 경우", 940), ("생기는 일", 788)], [["대화 화면에서 대화가 길어졌을 때", "오류 없이 오래된 대화부터 빠져요"], ["대화 화면에 긴 글을 한 번에 붙였을 때", "글이 너무 길다는 오류가 나요"], ["명령 뒤에 긴 글을 붙여 질문했을 때", "오류 없이 앞부분을 빼고 읽어요"]], fs=32, rowh=88, attrs=STAGGER(3)))
d.save("long", o, "메모리를 아끼려고 컨텍스트를 너무 줄이면 모델이 글을 다 읽지 못해요. 질문뿐 아니라 앞에서 나눈 대화, 붙여 넣은 글, 모델이 쓸 답까지 모두 컨텍스트에 들어가기 때문이에요. 길이를 넘겼을 때 생기는 일은 글을 넣은 방법에 따라 달라요. 대화가 길어지면 오래된 말부터 빠져요. 대화 화면에 긴 글을 한 번에 붙이면 오류가 나요. 명령 뒤에 글을 붙여 질문하면 오류 없이 앞부분을 빼고 읽어요. 오류가 나면 바로 고치면 되지만, 오류 없이 빠진 경우에는 답만 보고 알기 어려워요. 이 결과는 Ollama 0.40.25와 0.40.26에서 확인했어요. 그림의 막대 길이는 설명하려고 정했고 실제 비율은 아니에요.")

# ===== part 4
o = d.page("round", "4. 양자화 Q4와 Q8", "양자화는 숫자를 반올림해 짧게 저장해요")
for k, (h_, n_, c_, s_) in enumerate((("Q8", 33, MOE, "숫자 하나에 8비트, 나타낼 수 있는 값 256가지"), ("Q4", 9, WT, "숫자 하나에 4비트, 나타낼 수 있는 값 16가지"))):
    y = 330 + k * 280
    o.append(p(f"position:absolute;left:96px;top:{y - 50}px;font-family:{MONO};font-size:60px;font-weight:700;color:{c_}", h_))
    o.append(p(f"position:absolute;left:300px;top:{y - 3}px;width:1480px;height:6px;border-radius:3px;background:{c_}", ""))
    for i in range(n_):
        o.append(p(f"position:absolute;left:{300 + i * 1480 / (n_ - 1) - 2:.0f}px;top:{y - 26}px;width:4px;height:52px;background:{c_}", ""))
    px = 300 + 0.68 * 1480
    near = 300 + round(0.68 * (n_ - 1)) * 1480 / (n_ - 1)
    o.append(p(f"position:absolute;left:{px - 14:.0f}px;top:{y - 86}px;width:28px;height:28px;border-radius:50%;background:{INK}", ""))
    o.append(p(f"position:absolute;left:{near - 16:.0f}px;top:{y - 16}px;width:32px;height:32px;border-radius:50%;background:{CTX};border:4px solid #FFFFFF", "", fade(1)))
    o.append(txt(300, y + 48, 1480, s_, 32, c_, True))
o.append(caption(790, "검은 점은 원래 값, 주황 점은 반올림한 값이에요. 간격이 넓을수록 차이가 커져요.", 2, size=32))
o.append(caption(858, "세로줄의 개수는 그림에서 줄였어요. 이름 뒤의 K_M은 압축하는 방식의 종류예요.", 2, color=GRAY, size=28))
d.save("round", o, "컨텍스트는 길이를 줄여서, 가중치는 압축해서 메모리를 아껴요. 이 압축이 2강에서 이름으로 본 양자화예요. 가중치는 소수점 아래가 긴 숫자 수십억 개라서 그대로 저장하면 파일이 커요. 그래서 미리 정해 둔 값 가운데 가장 가까운 것으로 반올림해서 저장해요. Q8은 숫자 하나를 8비트로 적으니 256가지, Q4는 4비트로 적으니 16가지 값을 나타내요. 가짓수가 적으면 파일은 작아지지만, 값 사이의 간격이 넓어서 원래 값과 더 많이 달라져요. 실제로는 숫자를 작은 묶음으로 나누고 묶음마다 간격을 따로 정하는데, 계산하는 식은 이 강의에서 다루지 않아요.", part=("p4", "양자화 Q4와 Q8"))

o = d.page("files", "4. 양자화 Q4와 Q8", "같은 0.6B 모델인데 Q4 파일이 243MB 작아요")
t = term("files", [("cmd", "ollama ls")] + [("out", l) for l in O("182-05").split("\n")], fs=32, lh=1.7, title="리눅스 서버 · 0.6B 모델 두 줄만")
r8, r4 = t.find("Q8_0"), t.find("Q4_K_M")
o += [t.html(), t.mark(1, r8, "639 MB", MOE), t.mark(1, r4, "396 MB", WT), t.under(1, r8, "Q8_0", MOE), t.under(1, r4, "Q4_K_M", WT)]
yb = 200 + t.h + 80
o.append(bar(300, yb, 639 * 1.9, 110, MOE, 2, label_="Q8_0", value="639MB", fs=36))
o.append(bar(300, yb + 160, 396 * 1.9, 110, WT, 2, label_="Q4_K_M", value="396MB", fs=36))
o.append(caption(yb + 330, "비트는 절반인데 파일은 62%예요. 묶음마다 적는 정보와 덜 압축한 부분이 더 들어 있어요.", 3))
d.save("files", o, "2강에서 본 Qwen3 0.6B를 압축 방식이 다른 두 파일로 받아서 크기를 비교했어요. Q8_0은 639MB, Q4_K_M은 396MB예요. 8비트를 4비트로 줄였으니 절반이 될 것 같지만 그보다 커요. 묶음마다 간격을 어떻게 정했는지도 파일에 적어야 하고, 일부는 덜 압축해 두기 때문이에요. Q8_0은 Qwen이, Q4_K_M은 unsloth가 올린 파일이에요. 강사는 파일을 따로 내려받아 등록해서, 여러분이 받으면 ID가 화면과 다르게 나와요. 크기를 비교하려고 받은 모델이니 실습할 때는 받지 않아도 돼요.")

o = d.page("per_b", "4. 양자화 Q4와 Q8", "파라미터 10억 개에 Q4는 0.6~0.7GB, Q8은 1.1GB쯤이에요")
o.append(table(96, 210, 1728, [("모델", 660), ("파라미터 수", 340), ("파일", 320), ("10억 개당 크기", 408)],
               [["Qwen3 0.6B · Q8_0", "5.96억", "0.639GB", "1.07GB"], ["Qwen3 0.6B · Q4_K_M", "5.96억", "0.396GB", "0.66GB"], ["Qwen3 4B · Q4_K_M", "40억", "2.5GB", "0.63GB"]],
               fs=38, rowh=106, attrs=STAGGER(1, 90), colors={(0, 3): MOE, (1, 3): WT, (2, 3): WT}))
o.append(caption(690, "이름의 B 앞 숫자에 0.65를 곱하면 Q4 파일의 크기를 짐작할 수 있어요.", 2, size=36))
c = Code(96, 770, 1728, "30 * 0.65   # 30B 모델의 Q4 파일은 약 19.5GB", title="파일 크기 짐작하기", fs=36, sid="per_b")
o += [f'<div{rise(3)}>' + c.html() + '</div>', c.mark(3, 0, "19.5GB", CTX)]
d.save("per_b", o, "파라미터는 가중치를 이루는 숫자 하나하나를 말해요. 이름에 있는 B는 10억이라는 뜻이고, 0.6B 모델에는 실제로 5억 9,600만 개쯤 있어요. 파일 크기를 파라미터 수로 나눠 보니 10억 개에 Q8은 1.07GB, Q4는 0.66GB였어요. 4B 모델의 Q4도 0.63GB로 비슷해요. 그래서 이름에 적힌 숫자에 0.65를 곱하면 Q4 파일의 크기가 대강 나와요. 30B라면 19.5GB쯤인데, 라이브러리에 있는 qwen3 30b-a3b의 Q4 파일은 19GB예요. 모델마다 조금씩 다르니 받기 전에 라이브러리 페이지에서 정확한 크기를 확인해요.")

# ===== part 5
o = d.page("mine", "5. 크기 고르기", "메모리를 확인하고 절반쯤만 모델에 써요")
for k, (os_, how, c_) in enumerate((("macOS", "Apple 메뉴의 '이 Mac에 관하여'에서 메모리를 확인해요", WT), ("Windows", "작업 관리자의 성능 탭에서 메모리와 GPU를 확인해요", BL))):
    y = 210 + k * 120
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:260px;font-size:40px;font-weight:700;color:{c_}", os_))
    o.append(txt(370, y + 4, 1450, how, 34))
o.append(p(f"position:absolute;left:96px;top:490px;width:864px;height:150px;border-radius:14px 0 0 14px;background:{SLATE};color:#FFFFFF;font-size:36px;font-weight:700;line-height:150px;text-align:center", "운영체제, 브라우저, 편집기"))
o.append(p(f"position:absolute;left:960px;top:490px;width:864px;height:150px;border-radius:0 14px 14px 0;background:{WT};color:#FFFFFF;font-size:36px;font-weight:700;line-height:150px;text-align:center", "모델", rise(1)))
o.append(txt(96, 420, 1728, "메모리가 16GB인 노트북이라면 모델에 8GB쯤 써요", 36, INK, True))
o.append(caption(700, "절반은 시작할 때의 기준이에요. 평소 쓰는 프로그램을 켜 두고 실행하면서 조절해요.", 2, size=34))
o.append(caption(770, "그래픽 카드가 따로 있는 PC에서는 모델이 GPU 메모리에 모두 들어가야 빨라요.", 2, color=GRAY, size=28))
d.save("mine", o, "이제 내 컴퓨터의 메모리를 확인해요. macOS는 Apple 메뉴의 이 Mac에 관하여에, Windows는 작업 관리자의 성능 탭에 나와요. 운영체제와 브라우저, 편집기도 메모리를 쓰니 전부 모델에 쓸 수는 없어요. 처음에는 절반쯤을 모델에 쓴다고 정해요. 16GB 노트북이라면 8GB예요. 절반은 공식 문서에 나온 기준이 아니라 강사가 정한 값이에요. 평소 쓰는 프로그램을 켜 둔 채 모델을 실행해 보고, 컴퓨터가 느려지면 컨텍스트를 줄이거나 작은 모델로 바꿔요.", part=("p5", "크기 고르기"))

o = d.page("pick", "5. 크기 고르기", "메모리별로 들어가는 모델과 컨텍스트 길이")
o.append(table(96, 210, 1728, [("내 메모리", 300), ("모델에 쓸 메모리", 340), ("들어가는 조합", 740), ("계산한 값", 348)],
               [["8GB", "4GB", "qwen3 4b Q4, 4,096토큰", "3.1GB"], ["16GB", "8GB", "qwen3 4b Q4, 32,768토큰", "7.3GB"], ["32GB", "16GB", "qwen3 4b Q4, 65,536토큰", "12.2GB"]],
               fs=40, rowh=118, attrs=STAGGER(1, 90), colors={(0, 3): OK, (1, 3): OK, (2, 3): OK}))
o.append(caption(730, "메모리가 남으면 컨텍스트를 늘리거나 더 큰 모델을 시험해요.", 2, size=34))
o.append(caption(800, "긴 글을 읽을 일이 없다면 더 큰 모델부터 시험해요. 큰 모델이 대체로 덜 틀려요.", 2, color=GRAY, size=28))
d.save("pick", o, "메모리마다 어떤 조합이 들어가는지 memory.py로 계산했어요. 메모리가 8GB이면 모델에 4GB쯤 쓸 수 있으니 4b 모델을 4,096토큰으로 실행해요. 필요한 메모리는 3.1GB예요. 16GB이면 32,768토큰으로 늘려도 7.3GB이고, 32GB이면 65,536토큰까지 늘려도 12.2GB예요. 그렇다고 컨텍스트를 항상 최대로 늘릴 필요는 없어요. 긴 문서를 읽을 일이 없다면 남는 메모리로 더 큰 모델을 시험해 봐요. 층 수는 모델마다 달라서 다른 모델을 쓸 때는 다시 계산해야 해요. 후보를 정하면 실행해 보고 ollama ps로 확인해요.")

o = d.page("moe", "5. 크기 고르기", "30B-A3B의 메모리는 30B, 계산량은 3B예요")
o.append(chip(96, 215, "qwen3:30b-a3b", INK, fs=48))
o.append(txt(560, 222, 1264, "30b는 파라미터 전체, a3b는 토큰 하나를 만들 때 쓰는 파라미터예요", 32, SUB))
for i in range(30):
    x, y = 96 + (i % 10) * 104, 350 + (i // 10) * 104
    on = i in (3, 14, 27)
    o.append(p(f"position:absolute;left:{x}px;top:{y}px;width:88px;height:88px;border-radius:12px;background:{WT}", ""))
    if on:
        o.append(p(f"position:absolute;left:{x}px;top:{y}px;width:88px;height:88px;border-radius:12px;background:{CTX}", "", fade(1)))
o.append(txt(1200, 360, 624, "300억 개가 모두 메모리에 있어요", 36, WT, True))
o.append(txt(1200, 430, 624, "계산하면 19.5GB, 라이브러리에는 19GB", 32, INK))
o.append(txt(1200, 530, 624, "약 30억 개만 골라 계산해요", 36, CTX, True, fade(1)))
o.append(txt(1200, 600, 624, "같은 크기의 모델보다 답이 빨라요", 32, INK, False, fade(1)))
o.append(caption(730, "뒤의 3만 보고 3B 모델이라고 생각하면 메모리가 모자라요.", 2, size=36, color=ERR))
o.append(caption(806, "이런 모델을 MoE(전문가 혼합)라고 해요. 그림의 사각형 하나는 약 10억 개예요.", 2, color=GRAY, size=28))
d.save("moe", o, "이름에 A와 숫자가 하나 더 붙은 모델이 있어요. 30b-a3b라면 파라미터는 모두 300억 개인데, 토큰 하나를 만들 때는 그중 30억 개쯤만 골라서 계산해요. 이런 모델을 MoE, 우리말로 전문가 혼합 모델이라고 해요. 어느 30억 개를 고를지는 토큰마다 달라서, 300억 개가 모두 메모리에 올라가 있어야 해요. 그래서 메모리는 30B 모델처럼 많이 쓰고, 답은 같은 크기의 다른 모델보다 빨리 나와요. 이름 끝의 3만 보고 3B 모델로 생각해서 받지 않도록 조심해요. 그림에서 주황색 사각형의 위치는 예로 골랐고, 이 모델을 수업에서 실행해 보지는 않았어요.")

o = d.page("verbose", "5. 크기 고르기", "--verbose의 eval rate로 속도를 재요")
v = [l.strip() for l in O("182-08").split("\n") if l.strip()]
ASKV = '"…월요일에 가도 되나요? 한 문장으로 답해 주세요."'
rows = [("cmd", f"ollama run {M} --verbose {ASKV}")] + [("ai", v[0])] + [("out", l) for l in v[1:]]
t = term("verbose", rows, fs=28, lh=1.65, title="리눅스 서버(CPU 4개, GPU 없음)")
o += [t.html(), t.under(1, 0, "--verbose", CTX), t.mark(2, t.find("load duration"), v[2], GRAY), t.tag(2, t.find("load duration"), "모델을 메모리에 올린 시간", GRAY),
      t.mark(3, t.find("eval rate:", 1), v[-1], CTX), t.tag(3, t.find("eval rate:", 1), "1초에 만든 토큰 수", CTX)]
assert v[2].startswith("load duration") and v[-1].startswith("eval rate")
o.append(caption(200 + t.h + 40, "속도는 컴퓨터마다 달라요. 내 컴퓨터에서 세 번 재고 가운데 값을 적어요.", 4))
d.save("verbose", o, "메모리에 들어가도 답이 너무 느리면 쓰기 어려워요. 명령에 --verbose를 붙이면 답 아래에 걸린 시간이 나와요. 맨 아래의 eval rate는 모델이 1초에 만든 토큰 수이고, 클수록 답이 빨리 나와요. 이름이 비슷한 prompt eval rate는 질문을 읽는 속도예요. load duration은 모델을 메모리에 올린 시간이에요. 이 서버에서는 6.3초가 걸렸는데, 모델이 메모리에 남아 있는 동안 다시 질문하면 이 시간이 줄어요. eval rate는 6.41로 느린 편이에요. GPU가 없는 서버에서 쟀기 때문이에요. 여러분 컴퓨터에서는 다른 프로그램을 닫고 세 번 재서 가운데 값을 적어 보세요. 질문의 앞부분은 화면에서 줄였어요.")

# ===== part 6
o = d.page("monday", "6. 업무에 적용하기", "0.6B 모델은 월요일에 쉰다는 말을 읽고도 틀렸어요")
one = lambda k: O(k).split("\n")[0].strip()  # noqa: E731
t = term("monday", [("you", "수령 창구는 월요일에 쉬고, 화요일부터 일요일까지 오전 10시에 열어요. 월요일에 가도 되나요?")], fs=32, title="같은 질문을 세 모델에")
o.append(t.html())
R = (("0.6B · Q4", "396MB", one("182-06"), ERR, "질문에 답하지 않았어요"), ("0.6B · Q8", "639MB", one("182-07"), ERR, "'네'라고 틀리게 답했어요"), ("4B · Q4", "2.5GB", v[0], OK, "맞게 답했어요"))
for k, (m_, s_, a_, c_, j_) in enumerate(R):
    y = 200 + t.h + 50 + k * 160
    o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:96px;top:{y}px;width:280px;font-size:36px;font-weight:700;color:{INK}", m_) + p(f"position:absolute;left:96px;top:{y + 54}px;width:280px;font-size:28px;color:{GRAY}", s_)
             + p(f"position:absolute;left:400px;top:{y + 10}px;width:960px;font-size:36px;line-height:1.4;color:{INK};word-break:keep-all", e(a_)) + p(f"position:absolute;left:1390px;top:{y + 10}px;width:434px;font-size:32px;font-weight:700;color:{c_}", j_) + '</div>')
o.append(caption(200 + t.h + 50 + 490, "질문 하나로 순위를 정하지 않아요. 업무에서 받는 질문 여러 개로 확인해요.", 4))
d.save("monday", o, "질문에 수령 창구가 월요일에 쉰다고 적고, 월요일에 가도 되는지 세 모델에 물었어요. 0.6B 모델의 Q4는 첫 낱말부터 어색했고, 쉬는 날과 여는 시간만 되풀이했어요. 덜 압축한 Q8은 네라고 답한 다음 질문을 그대로 따라 적었어요. 4B는 가면 안 된다고 맞게 답했지만 훨씬 느렸어요. 같은 서버에서 잰 eval rate가 4B는 6.41, 0.6B의 Q4는 37.53, Q8은 45.12예요. 세 모델에 한 번씩만 질문한 결과라서 이것만으로 순위를 정하면 안 돼요. 질문 여러 개로 비교하는 방법은 로컬 모델 골라 쓰기 3강에서 배워요. 화면에서는 줄였지만, 질문 끝에 한 문장으로 답해 달라는 말도 붙였어요.", part=("p6", "업무에 적용하기"))

o = d.page("split", "6. 업무에 적용하기", "PROCESSOR에 CPU가 섞여 나오면 GPU 메모리가 모자라요")
o.append(table(96, 210, 1728, [("PROCESSOR", 560), ("뜻", 640), ("할 일", 528)],
               [["100% GPU", "GPU 메모리에 모두 들어갔어요", "그대로 써요"], ["48%/52% CPU/GPU", "일부를 CPU가 계산해요", "컨텍스트나 모델을 줄여요"], ["100% CPU", "GPU를 쓰지 않아요", "속도를 재 보고 정해요"]],
               fs=36, rowh=122, attrs=STAGGER(1, 90), mono_cols=(0,), colors={(0, 0): OK, (1, 0): CTX, (2, 0): ERR}))
o.append(caption(750, "오류는 나오지 않고 답만 느려져요. 답이 갑자기 늦어지면 ollama ps부터 확인해요.", 2, size=34))
o.append(caption(820, "그래픽 카드가 없는 노트북이라면 100% CPU로 나와도 문제가 아니에요.", 2, color=GRAY, size=28))
d.save("split", o, "모델이 GPU 메모리보다 커도 Ollama는 오류를 내지 않을 때가 많아요. 들어가는 만큼만 GPU 메모리에 올리고, 나머지는 일반 메모리에 올려서 CPU로 계산해요. 답은 나오지만 많이 느려질 수 있어요. CPU가 나눠서 계산하고 있는지는 ollama ps의 PROCESSOR에서 확인해요. 48%/52% CPU/GPU라면 모델의 절반쯤이 GPU 메모리에 들어가지 못했다는 뜻이에요. 이때는 컨텍스트 길이를 줄이거나 더 작은 모델로 바꿔요. 가운데 줄은 Ollama 문서에 나온 예이고, 강사의 Mac에서는 항상 100% GPU로 나왔어요. 그래픽 카드가 없는 노트북이라면 100% CPU로 나오는 것이 당연해요.")

o = d.page("j_small", "6. 업무에 적용하기", "8GB 노트북으로 짧은 문의를 분류해요")
o.append(table(96, 200, 1060, [("확인할 것", 380), ("이 업무의 조건", 680)], [["글의 길이", "문의 한 건이 두세 문장이에요"], ["모델에 쓸 메모리", "8GB의 절반, 4GB쯤"], ["컨텍스트 길이", "4,096토큰이면 충분해요"], ["필요한 메모리", "0.6 + 2.5 = 3.1GB"]], fs=34, rowh=126, attrs=STAGGER(1, 90), colors={(3, 1): OK}))
o.append(f'<div{rise(2)}>' + nbox(1240, 260, 584, 260, "4B Q4, 4,096토큰", OK, fs=44, mono=False) + '</div>')
o.append(txt(1240, 550, 584, "쓰지 않는 브라우저 탭을 닫고 실행해요. 더 작은 모델로 바꾸면 답도 다시 확인해요.", 32, INK, True, rise(3)))
d.save("j_small", o, "첫 번째 업무는 메모리가 8GB인 노트북에서 고객 문의를 배송, 교환, 결제로 나누는 일이에요. 문의가 두세 문장이라 컨텍스트가 길지 않아도 돼요. 4,096토큰으로 계산하면 3.1GB라서 모델에 쓸 4GB 안에 들어가요. 대화 화면에서 /set parameter num_ctx 4096을 입력하면 이 길이로 바뀌어요. 남는 메모리가 많지 않으니 쓰지 않는 브라우저 탭은 닫아요. 답을 더 빨리 받으려고 작은 모델로 바꿨다면, 0.6B 모델의 예처럼 틀린 답이 늘지 않는지도 확인해요. 이 업무의 조건은 계산을 연습하려고 지어냈어요.")

o = d.page("j_long", "6. 업무에 적용하기", "긴 회의록을 다 읽었는지 첫 안건을 물어서 확인해요")
t = term("j_long", [("you", "(안건 219개짜리 회의록) 1번 안건에서 정한 상품 이름은 무엇인가요?")], fs=32, title="같은 회의록에 컨텍스트 길이만 바꿔서")
o.append(t.html())
LONG = [[q.strip() for q in l_.split("|")] for l_ in O("182-10").split("\n")]
assert [x[:2] for x in LONG] == [["4096토큰", "읽은 조각 2050개"], ["16384토큰", "읽은 조각 9189개"]]  # label text of gen_responses.py
for k, (_, _, a_) in enumerate(LONG):
    y = 200 + t.h + 56 + k * 230
    c_ = (ERR, OK)[k]
    o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:96px;top:{y}px;width:320px;font-size:42px;font-weight:700;color:{INK}", ("4,096토큰", "16,384토큰")[k])
             + p(f"position:absolute;left:96px;top:{y + 62}px;width:320px;font-size:28px;color:{SUB}", ("2,050토큰을 읽었어요", "9,189토큰을 읽었어요")[k])
             + p(f"position:absolute;left:440px;top:{y + 4}px;width:920px;font-size:34px;line-height:1.45;color:{INK};word-break:keep-all", e(a_))
             + p(f"position:absolute;left:1420px;top:{y + 4}px;width:404px;font-size:34px;font-weight:700;color:{c_}", ("첫 안건을 못 읽었어요", "맞게 답했어요")[k]) + '</div>')
o.append(caption(200 + t.h + 56 + 450, "맨 앞에만 나오는 내용을 물어요. 답하지 못하면 컨텍스트를 늘리거나 회의록을 나눠요.", 3, size=34))
o.append(caption(200 + t.h + 56 + 520, "16,384토큰이면 2.4 + 2.5 = 4.9GB예요. 16GB 노트북에서 모델에 쓸 8GB 안에 들어가요.", 3, color=GRAY, size=28))
d.save("j_long", o, "두 번째 업무는 긴 회의록에서 내용을 찾는 일이에요. 안건이 219개인 회의록을 연습용으로 만들고, 1번 안건에만 겨울 상품의 이름을 적었어요. 회의록과 질문은 모두 9,189토큰이에요. 컨텍스트 길이가 4,096토큰일 때는 2,050토큰만 읽고, 그런 내용이 없다고 답했어요. 상품 이름을 물었으니 첫 안건을 읽지 못한 것을 바로 알았지만, 요약을 맡겼다면 첫 안건이 빠진 요약을 그대로 썼을 수도 있어요. 16,384토큰으로 늘리니 전체를 읽고 눈꽃노트라고 맞게 답했어요. 여러분도 긴 글을 맡기기 전에 맨 앞에만 나오는 내용을 먼저 물어보세요. 이 결과는 ollama run 명령 뒤에 글을 붙였을 때와 같은 방식으로 질문해서 받았어요.")

d.trouble([["ollama ps의 SIZE가 파일보다 훨씬 커요", "컨텍스트 길이가 길게 잡혔어요", "CONTEXT를 보고 num_ctx를 줄여요"],
           ["/set을 했는데 SIZE가 그대로예요", "새 설정은 다음 질문부터 적용돼요", "한 번 질문하고 다시 확인해요"],
           ["다시 켜니 num_ctx가 원래대로예요", "/set은 그 대화에서만 유지돼요", "다음 강의의 Modelfile로 저장해요"],
           ["답이 갑자기 느려졌어요", "PROCESSOR에 CPU가 섞였어요", "컨텍스트나 모델을 줄여요"],
           ["exceeds the available context size", "붙인 글이 컨텍스트보다 길어요", "num_ctx를 늘리거나 글을 나눠요"],
           ["긴 글의 앞부분을 모른다고 해요", "컨텍스트가 모자라 읽지 못했어요", "num_ctx를 늘리거나 글을 나눠요"],
           ["a3b 모델이 메모리에 안 들어가요", "메모리에는 30b가 모두 올라가요", "앞 숫자 30에 0.65를 곱해 봐요"]],
          "오늘 나온 문제는 대부분 오류 메시지가 없어요. 컴퓨터의 메모리가 부족해지거나, 답이 느려지거나, 모델이 긴 글의 앞부분을 모른다고 답해요. 오류가 나온 경우는 대화 화면에 긴 글을 한 번에 붙였을 때뿐이에요. 표에 있는 증상이 보이면 ollama ps부터 실행해서 SIZE, PROCESSOR, CONTEXT를 확인해요. 메모리가 모자란지 컨텍스트 길이가 문제인지 대부분 여기서 알 수 있어요.", fs=28, rowh=98)
d.recap([("쓸 메모리를 계산할 때", "파일 + 컨텍스트", "ollama ls의 SIZE + context_gb(토큰 수)", WT), ("실제 메모리를 확인할 때", "ollama ps", "SIZE, PROCESSOR, CONTEXT", WT), ("컨텍스트 길이를 바꿀 때", "num_ctx", "/set parameter num_ctx 8192", CTX),
         ("바꾼 설정을 확인할 때", "/show parameters", "User defined가 내가 바꾼 값", CTX), ("받기 전에 크기를 짐작할 때", "B 앞 숫자 × 0.65", "Q4_K_M 파일의 대략적인 크기", MOE), ("속도를 잴 때", "--verbose", "맨 아래 eval rate", OK)],
        "컨텍스트 길이와 운영 안내를 파일에 적어 우리 쇼핑몰용 모델을 만들고, 다른 실행 도구와 비교해요.",
        "모델을 받기 전에는 이름의 숫자에 0.65를 곱해서 파일 크기를 짐작해요. 받은 뒤에는 파일 크기에 컨텍스트 메모리를 더해 보고, 실행한 다음 ollama ps로 확인해요. 메모리가 모자라면 num_ctx부터 줄여요. 회사 서버라면 동시에 처리할 요청 수도 곱해야 해요. 4,096토큰짜리 요청 네 개를 동시에 처리하려면 컨텍스트 메모리가 16,384토큰만큼 필요해요. 다음 강의에서는 /set을 매번 입력하지 않도록 설정을 파일에 저장해요.")
d.cheatsheet("내 컴퓨터에 맞는 크기", ("명령", WT, [("ollama ls", "파일 크기. 가중치가 쓸 메모리와 비슷해요"), ("ollama ps", "실제 메모리, CPU와 GPU, 컨텍스트 길이"), ("/set parameter num_ctx 4096", "이 대화의 컨텍스트 길이 정하기"), ("/show parameters", "지금 설정 보기"), ("--verbose", "답 아래에 시간과 속도 보기"), ("ollama stop 이름", "모델을 메모리에서 내리기")]),
             ("계산과 이름", CTX, [("4,096토큰", "qwen3 4b에서 0.6GB"), ("16,384토큰", "2.4GB. 길이가 네 배면 메모리도 네 배"), ("동시 요청 네 건", "컨텍스트 메모리도 네 배"), ("Q4와 Q8", "10억 개에 0.6~0.7GB, 1.1GB쯤"), ("30b-a3b", "메모리는 30B, 계산량은 3B"), ("쓸 메모리", "내 메모리의 절반에서 시작하기")]),
             "한 장 요약이에요. 왼쪽은 확인하거나 설정할 때 쓰는 명령이고, 오른쪽은 메모리를 계산할 때 쓰는 값이에요. 0.6GB와 2.4GB는 qwen3 4b의 값이라 다른 모델을 쓰면 다시 계산해요. 동시 요청 수는 여러 사람이 함께 쓰는 서버를 준비할 때 곱해요.", kw=(400, 230))

ORDER = ["cover", "toc", "big41", "two", "one_token", "code_fn", "code_run", "ps_two", "default", "set_ctx", "after", "long", "round", "files", "per_b", "mine", "pick", "moe", "verbose", "monday", "split", "j_small", "j_long", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", WT, "들어가기", "big41", "two"), ("Code", OR, "컨텍스트가 쓰는 메모리", "one_token", "ps_two"), ("Settings", BL, "num_ctx 바꾸기", "default", "long"), ("Database", PUR, "양자화 Q4와 Q8", "round", "per_b"), ("Search", GR, "크기 고르기", "mine", "verbose"), ("Warning", RED, "업무에 적용하기", "monday", "j_long")],
         "여섯 파트로 진행해요. 파일은 2.5GB인데 메모리를 41.5GB 쓴 이유를 먼저 곱셈으로 계산해요. 그다음 컨텍스트 길이를 직접 바꾸고, 압축 방식이 다른 두 파일의 크기를 비교해요. 이 값으로 내 컴퓨터에 맞는 조합을 고른 뒤, 마지막 파트에서 작은 모델의 답을 확인하고 업무 두 가지에 적용해요.")
