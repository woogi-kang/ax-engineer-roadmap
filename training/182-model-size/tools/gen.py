"""Generates every slide of "내 컴퓨터에 맞는 크기" (로컬 LLM 시작하기 3강) and slides/deck.json.

Story: a 2.5GB file took 41.5GB of memory. Part 1 shows that scene and splits memory into weights and context. Part 2
computes the context part by hand and with memory.py, then checks it against two real ollama ps lines. Part 3 changes
num_ctx in the chat screen. Part 4 compares Q4 and Q8 files. Part 5 picks a size for my computer (what to look at, a
table from the same sum, MoE names, --verbose). Part 6 is the trap (a tiny model gets the closed day wrong), the
CPU/GPU split and two real jobs.

Every terminal line is real: tools/gen_responses.py ran Ollama 0.40.25 on an M1 Max 64GB. The 41.5GB line is the size
/api/ps reported on the same computer with the default context (2026-12-23, scope/180-187-local-llm.md).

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
RUNN = " 출력은 Mac(M1 Max, 64GB)의 Ollama 0.40.25에서 실제로 받은 결과예요. 컴퓨터가 다르면 숫자가 조금 달라요."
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
d.cover(["내 컴퓨터에", "맞는 크기"], ["모델이 쓸 메모리를 셈해 보고", "컨텍스트와 압축 정도를 골라요"], art,
        "지난 강의에서는 모델 이름을 읽고 받아 왔어요. 오늘은 그 모델이 내 컴퓨터에 들어가는지 봐요. 파일은 2.5GB인데 메모리를 41.5GB나 잡은 일이 있었어요. 파일 크기만 보고 고르면 이런 일이 생겨요. 메모리를 무엇이 쓰는지 곱셈으로 셈해 보고, 한 번에 볼 글의 길이와 압축 정도를 내 컴퓨터에 맞춰요.")

# ===== part 1
o = d.page("big41", "1. 들어가기", "파일은 2.5GB인데 메모리를 41.5GB 썼어요")
o.append(bar(400, 230, 2.5 * 32, 120, WT, None, label_="받은 파일", value="2.5GB", fs=36))
o.append(bar(400, 400, 41.5 * 28, 120, CTX, 1, label_="잡은 메모리", value="41.5GB", fs=36))
c = Code(96, 590, 1728, '{\n  "name": "qwen3:4b-instruct-2507-q4_K_M",\n  "size": 41484728401,\n  "context_length": 262144\n}', title="Ollama 서버가 알려 준 값 (/api/ps에서 세 칸만)", lang="json", fs=32, sid="big41")
o += [f'<div{rise(2)}>' + c.html() + '</div>', c.mark(3, c.find("size"), "41484728401", CTX), c.mark(4, c.find("context_length"), "262144", CTX), c.tag(4, c.find("context_length"), "이 숫자가 단서예요", CTX)]
d.save("big41", o, "강사 컴퓨터에서 실제로 있었던 일이에요. 받은 파일은 2.5GB인데, 모델을 켜고 보니 메모리를 41.5GB 잡고 있었어요. 메모리가 64GB인 맥이라 돌아갔지, 16GB 노트북이었다면 다른 프로그램까지 느려졌을 거예요. 아래는 Ollama 서버가 알려 준 값에서 세 칸만 옮긴 거예요. size가 잡은 메모리이고 바이트로 적혀 있어요. 41,484,728,401바이트면 약 41.5GB예요. 그 아래 context_length 262144가 단서예요. 이 숫자가 무엇인지 알면 메모리를 직접 정할 수 있어요. 막대 길이는 두 값의 차이를 보여 주려고 그렸어요.", part=("p1", "들어가기"))

o = d.page("two", "1. 들어가기", "메모리에는 가중치와 컨텍스트, 두 덩어리가 올라가요")
o.append(nbox(96, 250, 800, 300, "가중치", WT, "", order=1, fs=56, mono=False))
o.append(nbox(1024, 250, 800, 300, "컨텍스트", CTX, "", order=2, fs=56, mono=False))
o.append(p(f"position:absolute;left:896px;top:355px;width:128px;text-align:center;font-size:72px;font-weight:900;color:{INK}", "+"))
o.append(txt(96, 465, 800, "모델 파일에 든 숫자예요", 32, SUB, False, fade(1), "center"))
o.append(txt(1024, 465, 800, "지금 읽는 글을 적어 두는 메모예요", 32, SUB, False, fade(2), "center"))
o.append(txt(96, 580, 800, "파일 크기와 비슷해요. 모델을 바꿔야 달라져요.", 32, WT, True, fade(1), "center"))
o.append(txt(1024, 580, 800, "칸을 몇 개 잡느냐로 달라져요. 내가 정해요.", 32, CTX, True, fade(2), "center"))
o.append(caption(730, "토큰은 글을 잘게 나눈 조각이에요. 컨텍스트는 모델이 한 번에 볼 수 있는 조각 수예요.", 3, size=34))
o.append(caption(800, "토큰을 어떻게 나누는지는 LLM API와 프롬프팅 1강에서 봐요.", 3, color=GRAY, size=28))
d.save("two", o, "모델이 쓰는 메모리는 두 덩어리로 나눠 보면 돼요. 왼쪽 가중치는 모델 파일에 든 숫자예요. 학습하면서 정해진 값이라, 파일 크기만큼 그대로 메모리에 올라와요. 오른쪽 컨텍스트는 지금 읽는 글을 적어 두는 메모예요. 모델은 글을 토큰이라는 조각으로 나눠 읽고, 조각마다 메모를 남겨요. 메모 칸을 몇 개 잡을지가 컨텍스트예요. 앞 장에서는 262,144칸을 잡았어요. 가중치는 모델을 바꿔야 달라지지만, 컨텍스트 칸 수는 우리가 정할 수 있어요.")

# ===== part 2
o = d.page("one_token", "2. 컨텍스트가 쓰는 메모리", "조각 하나를 적을 때마다 147,456바이트를 써요")
FX = [("36", "층 수"), ("8", "층마다 묶음"), ("128", "묶음의 숫자"), ("2", "키와 값"), ("2", "숫자 하나의 바이트")]
for k, (n_, s_) in enumerate(FX):
    x = 96 + k * 360
    o.append(f'<div{rise(1)}{DELAY(k * 120)}>' + p(f"position:absolute;left:{x}px;top:260px;width:288px;height:190px;box-sizing:border-box;border-radius:16px;border:4px solid {CTX};background:#FFFFFF;font-family:{MONO};font-size:80px;font-weight:700;line-height:182px;text-align:center;color:{CTX}", n_)
             + p(f"position:absolute;left:{x - 20}px;top:468px;width:328px;font-size:30px;font-weight:700;text-align:center;color:{SUB}", s_) + '</div>')
    if k < 4:
        o.append(p(f"position:absolute;left:{x + 288}px;top:310px;width:72px;text-align:center;font-size:56px;font-weight:700;color:{GRAY}", "×"))
o.append(p(f"position:absolute;left:96px;top:590px;width:1728px;text-align:center;font-family:{MONO};font-size:72px;font-weight:700;color:{INK}", "= 147,456바이트", rise(2)))
o.append(caption(750, "4,096칸이면 0.6GB, 262,144칸이면 38.7GB예요. 가중치 2.5GB보다 훨씬 커져요.", 3, size=34))
o.append(caption(820, "네 숫자는 이 모델의 설정이에요. 외우지 않고, 칸 수에 비례한다는 것만 기억해요.", 3, color=GRAY, size=28))
d.save("one_token", o, "컨텍스트 메모 한 칸의 크기는 곱셈으로 나와요. qwen3 4b는 36개 층으로 되어 있어요. 층마다 메모 묶음이 8개, 묶음 하나에 숫자가 128개예요. 메모는 키와 값 두 벌이라 2를 곱하고, 숫자 하나가 2바이트라 또 2를 곱해요. 다 곱하면 147,456바이트, 약 0.15MB예요. 작아 보이지만 칸이 26만 개면 38.7GB가 돼요. 층 수나 묶음 수는 모델마다 달라요. 이 숫자를 외울 필요는 없어요. 칸 수를 두 배로 잡으면 이 메모리도 두 배라는 것만 가져가요.", part=("p2", "컨텍스트가 쓰는 메모리"))

o = d.page("code_fn", "2. 컨텍스트가 쓰는 메모리", "같은 곱셈을 함수로 적어요")
c = Code(96, 200, 1728, CONST + "\n\n\n" + FUNC, title="memory.py · 앞부분", fs=30, sid="code_fn", path="~/local-llm", lh=1.6)
o.append(c.html())
o.append(c.band(1, c.find("LAYERS"), c.find("BYTES"), CTX, 0.18))
o.append(c.mark(2, c.find("WEIGHTS_GB"), "2.5", WT))
o.append(c.mark(3, c.find("return tokens"), "tokens", CTX))
o.append(caption(200 + c.h + 34, "1_000_000_000으로 나눠 바이트를 GB로 바꿔요. 밑줄은 자릿수를 읽기 쉽게 끊은 거예요.", 4))
d.save("code_fn", o, "앞 장의 곱셈을 파이썬 함수로 옮겼어요. 위 네 줄이 이 모델의 설정이고, WEIGHTS_GB는 ollama ls에 나온 파일 크기예요. context_gb에 칸 수를 넣으면 그만큼 잡을 때 드는 GB를 돌려줘요. 곱셈 순서는 앞 장과 같아요. 마지막에 10억으로 나눠서 바이트를 GB로 바꿔요. 숫자 사이의 밑줄은 파이썬이 무시하니, 자릿수를 눈으로 세기 쉽게 넣은 거예요. 전체 코드는 이 강의 폴더의 src/memory.py에 있어요.")

o = d.page("code_run", "2. 컨텍스트가 쓰는 메모리", "26만 칸을 잡으면 41.2GB라는 답이 나와요")
c = Code(96, 196, 1728, LOOP, title="memory.py · 뒷부분", fs=24, sid="code_run", path="~/local-llm")
rows = [("cmd", "uv run memory.py")] + [("out", l) for l in O("182-01").split("\n")]
t = term("code_run", rows, y=196 + c.h + 26, fs=30, lh=1.7)
o += [c.html(), t.html()]
o += [t.mark(1, 1, "3.1GB", OK), t.mark(2, 4, "38.7GB", CTX), t.box(3, 4, "41.2GB", ERR)]
o.append(caption(196 + c.h + 26 + t.h + 36, "첫 장의 41.5GB와 거의 같아요. 메모리를 쓴 것은 파일이 아니라 26만 칸이었어요.", 4))
d.save("code_run", o, "칸 수 네 가지를 넣어 돌려 봤어요. 4,096칸이면 가중치까지 합쳐 3.1GB예요. 262,144칸이면 컨텍스트만 38.7GB이고, 합치면 41.2GB예요. 처음에 본 41.5GB와 거의 같죠. 모델이 커서가 아니라 메모 칸을 너무 많이 잡아서 생긴 일이었어요. 실제 값이 조금 더 큰 것은 계산하는 동안 쓰는 자리가 더 있어서예요. 이 셈으로는 어림만 하고, 정확한 값은 ollama ps로 봐요. 출력은 파이썬으로 실제로 실행한 결과예요.")

o = d.page("ps_two", "2. 컨텍스트가 쓰는 메모리", "칸을 네 배로 늘리니 3.2GB가 5.0GB가 됐어요")
t1 = ps("ps_two", "182-02", 200, title="4,096칸으로 켰을 때")
y2 = 200 + t1.h + 30
t2 = ps("ps_two", "182-03", y2, title="16,384칸으로 켰을 때")
o += [t1.html(), t2.html(), t1.mark(1, 2, "3.2 GB", OK), t1.box(1, 2, "4096", CTX), t2.mark(2, 2, "5.0 GB", CTX), t2.box(2, 2, "16384", CTX)]
y3 = y2 + t2.h + 44
for k, (lab, ctx, tot) in enumerate((("4,096칸", 0.6, "셈 3.1GB, 실제 3.2GB"), ("16,384칸", 2.4, "셈 4.9GB, 실제 5.0GB"))):
    y = y3 + k * 92
    o.append(txt(96, y + 6, 220, lab, 30, INK, True))
    o.append(split_bar(330, y, 60, 2.5, ctx, 170, 3))
    o.append(txt(330 + (2.5 + ctx) * 170 + 30, y + 6, 560, tot, 30, INK, True, fade(3)))
o.append(txt(330, y3 + 184, 425, "가중치 2.5GB는 그대로", 28, WT, True, fade(3)))
d.save("ps_two", o, "셈이 맞는지 실제로 켜서 확인했어요. 같은 모델, 같은 컴퓨터이고 칸 수만 바꿨어요. 4,096칸으로 켜면 SIZE가 3.2GB, 16,384칸으로 켜면 5.0GB예요. 우리 셈은 3.1과 4.9였으니 0.1GB쯤 차이가 나요. 아래 막대에서 청록색 가중치는 똑같고 주황색 컨텍스트만 길어졌어요. ollama ps의 CONTEXT 칸이 지금 잡은 칸 수예요. 메모리가 생각보다 크면 이 칸부터 봐요." + RUNN)

# ===== part 3
o = d.page("default", "3. num_ctx 바꾸기", "칸 수를 안 정하면 Ollama가 컴퓨터를 보고 정해요")
o.append(table(96, 210, 1728, [("그래픽 메모리", 640), ("기본 칸 수", 500), ("qwen3 4b를 켤 때 셈한 메모리", 588)],
               [["24GiB보다 적음", "4k (4,096칸)", "3.1GB"], ["24GiB부터 48GiB까지", "32k (32,768칸)", "7.3GB"], ["48GiB 이상", "256k (262,144칸)", "41.2GB"]],
               fs=38, rowh=122, attrs=STAGGER(1, 90), colors={(0, 2): OK, (1, 2): CTX, (2, 2): ERR}))
o.append(caption(750, "그래서 옆 사람과 ollama ps 숫자가 달라요. 틀린 게 아니에요.", 2, size=34))
o.append(caption(820, "Apple Silicon 맥은 그래픽과 메모리를 함께 써서, 메모리가 큰 맥일수록 칸을 많이 잡아요.", 2, color=GRAY, size=28))
d.save("default", o, "칸 수를 따로 정하지 않으면 Ollama가 그래픽 메모리를 보고 기본값을 골라요. 24GiB보다 적으면 4k, 48GiB 이상이면 256k예요. GiB는 GB와 거의 같은 단위라고 생각하면 돼요. 강사 맥은 메모리가 64GB라 256k가 잡혔고, 그래서 41.5GB였어요. 여러분 노트북은 대부분 첫 줄일 거예요. 오른쪽 칸은 앞에서 만든 셈으로 구한 값이에요. 기본값 표는 2026년 12월 23일에 Ollama 문서에서 확인했어요. 버전이 바뀌면 달라질 수 있으니 ollama ps의 CONTEXT로 확인해요.", part=("p3", "num_ctx 바꾸기"))

o = d.page("set_ctx", "3. num_ctx 바꾸기", "대화 화면에서 /set parameter num_ctx로 칸 수를 정해요")
L4 = O("182-04").split("\n")
rows = [("cmd", f"ollama run {M}")] + [(("cmd2" if l.startswith(">>>") else "out"), l) for l in L4]
t = term("set_ctx", rows, fs=27, lh=1.5)
o += [t.html(), t.mark(1, t.find("/set parameter"), "/set parameter num_ctx 8192", CTX), t.box(2, t.find("Set parameter"), "Set parameter 'num_ctx' to '8192'", OK),
      t.under(3, t.find("/show parameters"), "/show parameters", WT), t.rows_band(4, t.find("User defined"), t.find("User defined") + 1, CTX)]
o.append(why("컴퓨터가 고른 기본값 대신, 내 메모리에 맞는 칸 수를 직접 정해요", 5))
d.save("set_ctx", o, "질문 없이 ollama run과 모델 이름까지만 쳐서 대화 화면을 열어요. 거기서 슬래시로 시작하는 명령을 쳐요. /set parameter num_ctx 8192는 칸을 8,192개로 정하라는 말이에요. 바로 아래에 바뀌었다는 답이 나와요. /show parameters를 치면 지금 설정이 두 묶음으로 나와요. 위는 모델을 만든 쪽이 정한 값이고, 아래 User defined가 내가 바꾼 값이에요. 여기 있는 temperature 같은 다른 이름은 다음 과목에서 배우니 지금은 넘어가요. /bye로 나오면 이 설정은 사라져요. 다음 강의에서 설정을 이름으로 저장해 두는 방법을 배워요." + RUNN)

o = d.page("after", "3. num_ctx 바꾸기", "바꾼 뒤 한 번 묻고 ps를 보면 3.9GB예요")
t = ps("after", "182-09", 200, title="터미널 · 8,192칸으로 바꿔 한 번 물은 뒤")
o += [t.html(), t.box(1, 2, "8192", CTX), t.mark(2, 2, "3.9 GB", CTX)]
yb = 200 + t.h + 70
for k, (lab, ctx, real) in enumerate((("4,096칸", 0.6, "3.2GB"), ("8,192칸", 1.2, "3.9GB"), ("16,384칸", 2.4, "5.0GB"))):
    y = yb + k * 110
    c_ = INK if k == 1 else GRAY
    o.append(txt(96, y + 12, 220, lab, 32, c_, True))
    o.append(split_bar(330, y, 72, 2.5, ctx, 210, 3))
    o.append(txt(330 + (2.5 + ctx) * 210 + 30, y + 10, 300, real, 34, c_, True, fade(3)))
o.append(caption(yb + 360, "설정은 다음 질문부터 쓰여요. 바꾸기만 하고 ps를 보면 예전 숫자가 남아 있어요.", 4))
d.save("after", o, "8,192칸으로 바꾸고 안녕이라고 한 번 물은 뒤 나와서 ollama ps를 쳤어요. CONTEXT가 8192이고 SIZE는 3.9GB예요. 셈으로는 3.7GB였어요. 4,096칸과 16,384칸 사이에 들어가죠. 순서를 지켜야 해요. 설정을 바꾸기만 하면 모델은 아직 예전 칸 수로 메모리에 있어요. 다음 질문을 할 때 새 칸 수로 다시 켜요. 그래서 한 번 묻고 나서 확인해요. 아래 막대의 오른쪽 숫자는 모두 ps에 나온 실제 값이에요." + RUNN)

o = d.page("long", "3. num_ctx 바꾸기", "칸이 모자라면 오래된 글부터 빠지거나 오류가 나요")
o.append(txt(96, 200, 1728, "잡아 둔 칸에는 앞 대화, 붙여 넣은 글, 질문, 답이 모두 들어가야 해요.", 34, INK, True))
SEG = [("오래된 대화", 300, GRAY), ("붙여 넣은 글", 860, SLATE), ("질문", 200, BL), ("답", 360, WT)]
x = 96
for s_, w_, c_ in SEG:
    o.append(f'<div{rise(1)} style="position:absolute;left:{x}px;top:310px;width:{w_ - 8}px;height:130px;border-radius:12px;background:{c_};display:flex;align-items:center;justify-content:center">' + p("font-size:34px;font-weight:700;color:#FFFFFF;white-space:nowrap", s_) + '</div>')
    x += w_
o.append(outline(2, 382, 290, 1440, 170, CTX, 7, 14))
o.append(txt(382, 474, 1440, "잡아 둔 칸", 32, CTX, True, fade(2), "center"))
o.append(txt(96, 474, 284, "못 봐요", 32, ERR, True, fade(2), "center"))
o.append(table(96, 560, 1728, [("칸을 넘긴 때", 940), ("일어난 일", 788)], [["대화 화면에서 이야기가 길어졌어요", "오래된 대화부터 말없이 빠져요"], ["대화 화면에 긴 글을 한 번에 붙였어요", "글이 칸보다 길다는 오류가 나요"], ["명령 뒤에 긴 글을 붙여 한 번 물었어요", "앞부분이 말없이 빠진 채 답해요"]], fs=32, rowh=88, attrs=STAGGER(3)))
d.save("long", o, "그렇다고 칸을 무조건 줄이면 안 돼요. 칸에는 질문만 들어가는 게 아니라 앞에서 나눈 대화, 붙여 넣은 글, 모델이 쓸 답까지 모두 들어가요. 넘치면 어떻게 되는지 세 가지로 시험해 봤어요. 대화가 길어지면 오래된 말부터 빠져요. 긴 글 하나가 칸보다 길면 대화 화면에서는 오류가 나요. 명령 뒤에 글을 붙여 한 번 물으면 오류 없이 앞부분만 빠져요. 오류는 고치면 되지만, 말없이 빠지는 쪽은 알아채기 어려워요. 그림의 길이는 흐름을 보여 주려고 정한 예예요. 결과는 Ollama 0.40.25에서 확인했고 버전이 바뀌면 달라질 수 있어요.")

# ===== part 4
o = d.page("round", "4. 양자화 Q4와 Q8", "양자화는 숫자를 굵은 눈금에 맞춰 짧게 적는 일이에요")
for k, (h_, n_, c_, s_) in enumerate((("Q8", 33, MOE, "숫자 하나에 8비트, 눈금 256가지"), ("Q4", 9, WT, "숫자 하나에 4비트, 눈금 16가지"))):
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
o.append(caption(790, "검은 점이 원래 값, 주황 점이 눈금에 맞춘 값이에요. 눈금이 굵을수록 더 멀어져요.", 2, size=32))
o.append(caption(858, "눈금 수는 그림에서 줄였어요. 이름 뒤의 K_M은 압축하는 방식의 종류예요.", 2, color=GRAY, size=28))
d.save("round", o, "컨텍스트는 칸 수로 줄이고, 가중치는 압축으로 줄여요. 이 압축을 양자화라고 해요. 가중치는 소수점이 긴 숫자 수십억 개예요. 그대로 적으면 자리를 많이 차지하니, 정해 둔 눈금 가운데 가장 가까운 값으로 바꿔 적어요. Q8은 숫자 하나를 8비트로 적어서 눈금이 256가지, Q4는 4비트라 16가지예요. 눈금이 굵으면 파일은 작아지지만 원래 값에서 조금 더 멀어져요. 실제로는 숫자를 작은 묶음으로 나눠 묶음마다 눈금을 따로 맞춰요. 그림의 눈금 개수는 보기 좋게 줄인 거예요. 방법을 만드는 수식은 이 강의에서 다루지 않아요.", part=("p4", "양자화 Q4와 Q8"))

o = d.page("files", "4. 양자화 Q4와 Q8", "같은 0.6B 모델인데 Q4 파일이 243MB 작아요")
t = term("files", [("cmd", "ollama ls")] + [("out", l) for l in O("182-05").split("\n")], fs=32, lh=1.7, title="터미널 · 0.6B 두 줄만")
o += [t.html(), t.mark(1, 2, "639 MB", MOE), t.mark(1, 3, "396 MB", WT), t.under(1, 2, "Q8_0", MOE), t.under(1, 3, "Q4_K_M", WT)]
yb = 200 + t.h + 80
o.append(bar(300, yb, 639 * 1.9, 110, MOE, 2, label_="Q8_0", value="639MB", fs=36))
o.append(bar(300, yb + 160, 396 * 1.9, 110, WT, 2, label_="Q4_K_M", value="396MB", fs=36))
o.append(caption(yb + 330, "비트는 절반인데 파일은 62%예요. 묶음마다 적는 정보와 덜 압축한 부분이 함께 들어 있어서예요.", 3))
d.save("files", o, "2강에서 본 Hugging Face의 Qwen3 0.6B를 두 가지 압축으로 받아 크기를 견줬어요. Q8_0은 639MB, Q4_K_M은 396MB예요. 숫자를 8비트에서 4비트로 줄였으니 딱 절반이 될 것 같지만 그렇지 않아요. 묶음마다 눈금을 어떻게 맞췄는지 적은 정보가 함께 들어 있고, 일부는 덜 압축해 두기 때문이에요. 두 파일은 올린 곳도 달라요. 하나는 Qwen, 하나는 unsloth라는 곳에서 변환했어요. 받을 때는 누가 올렸는지도 봐요. 0.6B 모델은 비교하려고 받은 작은 모델이고, 실습에는 받지 않아도 돼요." + RUNN)

o = d.page("per_b", "4. 양자화 Q4와 Q8", "숫자 10억 개에 Q4는 0.6~0.7GB, Q8은 1.1GB쯤이에요")
o.append(table(96, 210, 1728, [("모델", 660), ("숫자 개수", 340), ("파일", 320), ("10억 개에", 408)],
               [["Qwen3 0.6B · Q8_0", "5.96억", "0.639GB", "1.07GB"], ["Qwen3 0.6B · Q4_K_M", "5.96억", "0.396GB", "0.66GB"], ["Qwen3 4B · Q4_K_M", "40억", "2.5GB", "0.63GB"]],
               fs=38, rowh=106, attrs=STAGGER(1, 90), colors={(0, 3): MOE, (1, 3): WT, (2, 3): WT}))
o.append(caption(690, "이름의 숫자에 0.65를 곱하면 Q4 파일 크기가 어림돼요.", 2, size=36))
c = Code(96, 770, 1728, "30 * 0.65   # 30B를 Q4로 받으면 약 19.5GB", title="어림", fs=36, sid="per_b")
o += [f'<div{rise(3)}>' + c.html() + '</div>', c.mark(3, 0, "19.5GB", CTX)]
d.save("per_b", o, "파일 크기를 숫자 개수로 나눠 봤어요. B는 10억이에요. 0.6B는 정확히는 5억 9,600만 개예요. 10억 개로 맞추면 Q8은 1.07GB, Q4는 0.6GB대예요. 4B도 비슷하죠. 그래서 이름에 적힌 B 숫자에 0.65를 곱하면 Q4 파일 크기가 대강 나와요. 받기 전에 내 컴퓨터에 들어갈지 볼 때 써요. 30B라면 19.5GB쯤이고, 라이브러리의 qwen3 30b-a3b Q4는 19GB로 나와 있어요. 모델마다 조금씩 다르니 마지막에는 라이브러리 페이지에 적힌 크기를 확인해요. 개수와 크기는 ollama show와 ollama ls에 나온 값이에요.")

# ===== part 5
o = d.page("mine", "5. 크기 고르기", "내 컴퓨터의 메모리를 보고 절반쯤만 모델에 줘요")
for k, (os_, how, c_) in enumerate((("macOS", "Apple 상품의 이 Mac에 관하여에서 메모리를 봐요", WT), ("Windows", "작업 관리자의 성능 탭에서 메모리와 GPU를 봐요", BL))):
    y = 210 + k * 120
    o.append(p(f"position:absolute;left:96px;top:{y}px;width:260px;font-size:40px;font-weight:700;color:{c_}", os_))
    o.append(txt(370, y + 4, 1450, how, 34))
o.append(p(f"position:absolute;left:96px;top:490px;width:864px;height:150px;border-radius:14px 0 0 14px;background:{SLATE};color:#FFFFFF;font-size:36px;font-weight:700;line-height:150px;text-align:center", "운영체제, 브라우저, 편집기"))
o.append(p(f"position:absolute;left:960px;top:490px;width:864px;height:150px;border-radius:0 14px 14px 0;background:{WT};color:#FFFFFF;font-size:36px;font-weight:700;line-height:150px;text-align:center", "모델에 줄 자리", rise(1)))
o.append(txt(96, 420, 1728, "16GB 노트북이라면 8GB쯤", 36, INK, True))
o.append(caption(700, "절반은 시작할 때 쓰는 어림이에요. 다른 프로그램을 켠 채로 돌려 보고 조절해요.", 2, size=34))
o.append(caption(770, "그래픽 카드가 따로 있는 PC는 그래픽 메모리에 다 들어갈 때 빨라요.", 2, color=GRAY, size=28))
d.save("mine", o, "이제 내 컴퓨터를 봐요. 맥은 Apple 상품의 이 Mac에 관하여, Windows는 작업 관리자의 성능 탭에 메모리가 나와요. 메모리를 전부 모델에 줄 수는 없어요. 운영체제와 브라우저, 편집기도 자리를 써요. 처음에는 절반쯤을 모델 몫으로 생각해요. 16GB 노트북이면 8GB예요. 절반은 정해진 규칙이 아니라 강사가 시작점으로 쓰는 어림이에요. 평소 쓰는 프로그램을 켠 채로 모델을 돌려 보고, 느려지면 칸 수를 줄이거나 작은 모델로 바꿔요. 그래픽 카드가 따로 있는 PC는 그래픽 메모리에 모델이 다 들어가야 빨라요.", part=("p5", "크기 고르기"))

o = d.page("pick", "5. 크기 고르기", "절반 안에 들어가는 조합을 골라요")
o.append(table(96, 210, 1728, [("내 메모리", 320), ("모델 몫", 280), ("들어가는 조합", 760), ("셈", 368)],
               [["8GB", "4GB", "qwen3 4b Q4, 4,096칸", "3.1GB"], ["16GB", "8GB", "qwen3 4b Q4, 32,768칸", "7.3GB"], ["32GB", "16GB", "qwen3 4b Q4, 65,536칸", "12.2GB"]],
               fs=40, rowh=118, attrs=STAGGER(1, 90), colors={(0, 3): OK, (1, 3): OK, (2, 3): OK}))
o.append(caption(730, "메모리가 남으면 칸을 늘리거나, 같은 메모리로 더 큰 모델을 써 봐요.", 2, size=34))
o.append(caption(800, "큰 모델일수록 실수가 적은 편이라, 긴 글을 안 읽는다면 칸보다 모델 크기에 메모리를 써요.", 2, color=GRAY, size=28))
d.save("pick", o, "앞에서 만든 셈으로 조합을 골라 봤어요. 8GB 노트북이면 모델 몫이 4GB쯤이라 4b 모델에 4,096칸이 들어가요. 3.1GB예요. 16GB면 32,768칸까지 넣어도 7.3GB예요. 32GB면 65,536칸을 넣어도 12.2GB라 여유가 있어요. 하지만 칸을 끝까지 늘리는 것만이 답은 아니에요. 긴 문서를 읽을 일이 없으면 남는 메모리로 더 큰 모델을 써 보는 쪽이 나을 때가 많아요. 모델마다 층 수가 달라서 다른 모델은 셈이 달라져요. 후보가 정해지면 켜 보고 ollama ps로 확인해요.")

o = d.page("moe", "5. 크기 고르기", "30B-A3B는 메모리는 30B만큼, 계산은 3B만큼 써요")
o.append(chip(96, 215, "qwen3:30b-a3b", INK, fs=48))
o.append(txt(560, 222, 1264, "앞 30b는 가진 숫자, 뒤 a3b는 조각 하나를 쓸 때 켜는 숫자예요", 32, SUB))
for i in range(30):
    x, y = 96 + (i % 10) * 104, 350 + (i // 10) * 104
    on = i in (3, 14, 27)
    o.append(p(f"position:absolute;left:{x}px;top:{y}px;width:88px;height:88px;border-radius:12px;background:{WT}", ""))
    if on:
        o.append(p(f"position:absolute;left:{x}px;top:{y}px;width:88px;height:88px;border-radius:12px;background:{CTX}", "", fade(1)))
o.append(txt(1200, 360, 624, "30칸 모두 메모리에 올라와요", 36, WT, True))
o.append(txt(1200, 430, 624, "Q4 어림 19.5GB, 라이브러리에는 19GB", 32, INK))
o.append(txt(1200, 530, 624, "그중 3칸만 계산해요", 36, CTX, True, fade(1)))
o.append(txt(1200, 600, 624, "크기에 비해 답이 빨라요", 32, INK, False, fade(1)))
o.append(caption(730, "이름의 A3B만 보고 3B 크기로 생각하면 메모리가 모자라요.", 2, size=36, color=ERR))
o.append(caption(806, "이런 모델을 MoE(전문가 섞기)라고 해요. 그림의 한 칸은 약 10억 개를 뜻해요.", 2, color=GRAY, size=28))
d.save("moe", o, "이름에 A와 숫자가 하나 더 붙은 모델이 있어요. 30b-a3b라면 가진 숫자는 300억 개인데, 조각 하나를 쓸 때마다 그중 30억 개쯤만 골라 계산해요. 이런 모델을 MoE라고 해요. 여러 전문가 가운데 그때 필요한 몇 명만 부르는 방식이에요. 어떤 칸을 부를지는 조각마다 달라져서, 30칸이 모두 메모리에 올라와 있어야 해요. 그래서 메모리는 30B로 셈하고, 빠르기는 작은 모델에 가깝다고 생각해요. 가장 흔한 착각이 a3b만 보고 3B 모델로 여기는 거예요. 그림에서 켜진 칸의 자리는 예로 고른 거예요. 이 모델은 받지 않고 이름만 읽어요.")

o = d.page("verbose", "5. 크기 고르기", "빠르기는 --verbose의 eval rate로 봐요")
v = [l.strip() for l in O("182-08").split("\n") if l.strip()]
ASKV = '"…월요일에 가도 되나요? 한 문장으로 답해 주세요."'
rows = [("cmd", f"ollama run {M} --verbose {ASKV}")] + [("ai", v[0])] + [("out", l) for l in v[1:]]
t = term("verbose", rows, fs=28, lh=1.65)
o += [t.html(), t.under(1, 0, "--verbose", CTX), t.mark(2, t.find("load duration"), v[2], GRAY), t.tag(2, t.find("load duration"), "메모리에 올린 시간. 처음에만 들어요", GRAY),
      t.mark(3, t.find("eval rate:", 1), v[-1], CTX), t.tag(3, t.find("eval rate:", 1), "1초에 쓴 조각 수", CTX)]
o.append(caption(200 + t.h + 40, "바쁜 컴퓨터에서 잰 값이라 빠르기 비교에는 쓰지 않아요. 내 컴퓨터에서 세 번 재서 가운데 값을 봐요.", 4))
d.save("verbose", o, "메모리에 들어가도 너무 느리면 쓰기 어려워요. 명령에 --verbose를 붙이면 답 아래에 걸린 시간이 나와요. 맨 아래 eval rate가 1초에 쓴 조각 수예요. 이 숫자가 클수록 답이 빨리 나와요. 이름이 비슷한 prompt eval rate는 질문을 읽는 빠르기라 달라요. load duration은 모델을 메모리에 올린 시간이에요. 처음 한 번만 들어서 두 번째 질문부터는 줄어요. 이 화면은 강사 컴퓨터가 다른 일로 바쁠 때 잰 값이에요. 여러분 컴퓨터에서 다른 프로그램을 닫고 세 번 재서 가운데 값을 적어요. 질문 앞부분은 화면에서 줄였고, 전체는 해설에 있어요.")

# ===== part 6
o = d.page("monday", "6. 함정과 실제 상황", "작은 모델이 쉬는 날에 와도 된다고 답했어요")
a4 = O("182-06").split("\n")[0]
a8 = O("182-07").split("</think>")[1].strip().split("\n")[0]
a4b = v[0]
t = term("monday", [("you", "우리 문구는 월요일에 쉬고, 화요일부터 일요일까지 오전 10시에 열어요. 월요일에 가도 되나요?")], fs=32, title="같은 질문을 세 모델에")
o.append(t.html())
R = (("0.6B · Q4", "396MB", a4, ERR, "틀렸어요"), ("0.6B · Q8", "639MB", a8, ERR, "질문을 되물었어요"), ("4B · Q4", "2.5GB", a4b, OK, "맞았어요"))
for k, (m_, s_, a_, c_, j_) in enumerate(R):
    y = 200 + t.h + 50 + k * 160
    o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:96px;top:{y}px;width:280px;font-size:36px;font-weight:700;color:{INK}", m_) + p(f"position:absolute;left:96px;top:{y + 54}px;width:280px;font-size:28px;color:{GRAY}", s_)
             + p(f"position:absolute;left:400px;top:{y + 10}px;width:1000px;font-size:36px;line-height:1.4;color:{INK};word-break:keep-all", e(a_)) + p(f"position:absolute;left:1430px;top:{y + 10}px;width:394px;font-size:34px;font-weight:700;color:{c_}", j_) + '</div>')
o.append(caption(200 + t.h + 50 + 490, "한 문제로 순위를 정하지는 않아요. 내 일에 쓰는 질문 여러 개로 확인해요.", 4))
d.save("monday", o, "같은 질문을 세 모델에 했어요. 월요일에 쉰다고 알려 주고 월요일에 가도 되는지 물었어요. 0.6B 모델은 Q4도 Q8도 제대로 답하지 못했어요. Q4는 가는 것이 좋다고 했고, Q8은 네라고 한 뒤 질문을 되풀이했어요. 압축을 덜 해도 작은 모델의 실수가 사라지지는 않았어요. 4B는 월요일에 쉬니 오면 안 된다고 맞혔어요. 다만 이 한 문제로 모델의 순위를 정하면 안 돼요. 여러 문제로 재서 고르는 방법은 로컬 모델 골라 쓰기 3강에서 배워요. Q8 답은 앞에 붙은 긴 생각 글을 빼고 마지막 문장만 옮겼어요. 실제로는 한 문장으로 답해 달라는 말도 붙여 물었어요." + RUNN, part=("p6", "함정과 실제 상황"))

o = d.page("split", "6. 함정과 실제 상황", "PROCESSOR에 CPU가 섞이면 메모리가 모자란 거예요")
o.append(table(96, 210, 1728, [("PROCESSOR 칸", 560), ("뜻", 640), ("할 일", 528)],
               [["100% GPU", "그래픽 메모리에 다 들어갔어요", "그대로 써요"], ["48%/52% CPU/GPU", "일부가 그래픽 메모리 밖에 있어요", "칸을 줄이거나 작은 모델로"], ["100% CPU", "그래픽 카드를 안 쓰고 있어요", "느려도 되는 일에만 써요"]],
               fs=36, rowh=122, attrs=STAGGER(1, 90), mono_cols=(0,), colors={(0, 0): OK, (1, 0): CTX, (2, 0): ERR}))
o.append(caption(750, "오류 없이 느려지기만 해서 놓치기 쉬워요. 답이 갑자기 느리면 ollama ps부터 봐요.", 2, size=34))
o.append(caption(820, "그래픽 카드가 없는 노트북은 100% CPU가 정상이에요.", 2, color=GRAY, size=28))
d.save("split", o, "모델이 메모리보다 커도 Ollama는 오류를 내지 않을 때가 많아요. 들어가는 만큼만 그래픽 메모리에 두고 나머지는 보통 메모리에서 CPU로 계산해요. 돌아가기는 하는데 많이 느려져요. 이걸 ollama ps의 PROCESSOR 칸으로 알 수 있어요. 48%/52% CPU/GPU라면 절반쯤이 밖에 나와 있다는 말이에요. 그럴 때는 num_ctx를 줄이거나 더 작은 모델을 써요. 표의 세 가지 모양은 Ollama 문서의 예를 옮겼고, 강사 맥에서는 늘 100% GPU로 나왔어요. 그래픽 카드가 따로 없는 노트북은 100% CPU로 나와도 고장이 아니에요.")

o = d.page("j_small", "6. 함정과 실제 상황", "8GB 노트북에서 문의를 분류할 때는 칸을 줄여요")
o.append(table(96, 200, 1060, [("따져 볼 것", 380), ("이 일에서는", 680)], [["글 길이", "문의 한 건이 두세 문장이에요"], ["모델 몫", "8GB의 절반, 4GB쯤"], ["필요한 칸", "4,096이면 넉넉해요"], ["셈", "0.6 + 2.5 = 3.1GB"]], fs=34, rowh=126, attrs=STAGGER(1, 90), colors={(3, 1): OK}))
o.append(f'<div{rise(2)}>' + nbox(1240, 260, 584, 260, "4B Q4, 4,096칸", OK, fs=44, mono=False) + '</div>')
o.append(txt(1240, 550, 584, "브라우저 탭을 줄이고 켜요. 그래도 느리면 답이 틀리지 않는지 보면서 작은 모델을 시험해요.", 32, INK, True, rise(3)))
d.save("j_small", o, "첫 번째 일이에요. 메모리 8GB 노트북에서 고객 문의를 배송, 교환, 결제로 나누려고 해요. 문의가 짧으니 긴 컨텍스트가 필요 없어요. 4,096칸이면 충분하고, 셈하면 3.1GB라 모델 몫 4GB 안에 들어가요. 대화 화면에서는 /set parameter num_ctx 4096을 쳐요. 메모리가 빠듯하니 안 쓰는 브라우저 탭은 닫아요. 더 작은 모델로 바꾸고 싶으면 빨라진 만큼 틀리지 않는지 꼭 함께 봐요. 조건은 셈을 연습하려고 지은 예예요.")

o = d.page("j_long", "6. 함정과 실제 상황", "긴 회의록은 칸을 늘리고 첫 안건을 물어 확인해요")
t = term("j_long", [("you", "(안건 219개짜리 회의록) 1번 안건에서 정한 상품 이름은 무엇인가요?")], fs=32, title="같은 회의록을 칸 수만 바꿔서")
o.append(t.html())
for k, l_ in enumerate(O("182-10").split("\n")):
    n_, read_, a_ = [q.strip() for q in l_.split("|")]
    y = 200 + t.h + 56 + k * 220
    c_ = (ERR, OK)[k]
    o.append(f'<div{rise(k + 1)}>' + p(f"position:absolute;left:96px;top:{y}px;width:320px;font-size:42px;font-weight:700;color:{INK}", ("4,096칸", "16,384칸")[k])
             + p(f"position:absolute;left:96px;top:{y + 62}px;width:320px;font-size:28px;color:{SUB}", ("읽은 조각 2,050개", "읽은 조각 9,189개")[k])
             + p(f"position:absolute;left:440px;top:{y + 4}px;width:920px;font-size:36px;line-height:1.45;color:{INK};word-break:keep-all", e(a_))
             + p(f"position:absolute;left:1420px;top:{y + 4}px;width:404px;font-size:34px;font-weight:700;color:{c_}", ("첫 안건이 빠졌어요", "맞았어요")[k]) + '</div>')
o.append(caption(200 + t.h + 56 + 450, "회의록 맨 앞에만 있는 내용을 물어요. 모르면 칸을 늘리거나 회의록을 나눠요.", 3, size=34))
o.append(caption(200 + t.h + 56 + 520, "16,384칸은 2.4 + 2.5 = 4.9GB라, 모델 몫이 8GB인 16GB 노트북에 들어가요.", 3, color=GRAY, size=28))
d.save("j_long", o, "두 번째 일은 긴 회의록이에요. 안건 219개짜리 회의록을 연습용으로 만들고, 1번 안건에만 겨울 상품 이름을 적었어요. 4,096칸에서는 9,189조각 가운데 2,050조각만 읽고 그런 내용이 없다고 답했어요. 이번에는 모른다고 답했지만, 요약을 시켰다면 첫 안건이 빠진 채 매끄러운 글이 나와서 알아채기 어려워요. 16,384칸으로 늘리니 모두 읽고 눈꽃스프링노트라고 맞혔어요. 그래서 긴 글을 맡길 때는 먼저 맨 앞의 내용을 물어봐요. 메모리는 4.9GB라 16GB 노트북에 들어가요. 두 답은 명령에 글을 붙여 한 번 물은 것과 같은 방식으로 실제로 받은 결과예요.")

d.trouble([["ollama ps의 SIZE가 파일보다 훨씬 커요", "컨텍스트 칸을 많이 잡았어요", "CONTEXT 칸을 보고 num_ctx를 줄여요"],
           ["/set을 했는데 SIZE가 그대로예요", "새 설정은 다음 질문부터 쓰여요", "한 번 묻고 다시 ollama ps를 쳐요"],
           ["다시 켜니 num_ctx가 돌아갔어요", "/set은 그 대화에서만 남아요", "다음 강의의 Modelfile로 저장해요"],
           ["답이 갑자기 느려졌어요", "PROCESSOR에 CPU가 섞였어요", "칸을 줄이거나 작은 모델로 바꿔요"],
           ["exceeds the available context size", "붙인 글이 칸보다 길어요", "num_ctx를 늘리거나 글을 나눠요"],
           ["긴 글의 앞 내용을 몰라요", "칸이 모자라 앞부분이 빠졌어요", "num_ctx를 늘리거나 글을 나눠요"],
           ["a3b 모델이 메모리에 안 들어가요", "메모리는 앞 숫자(30b)만큼 써요", "앞 숫자에 0.65를 곱해 봐요"]],
          "오늘 나온 문제는 대부분 오류 메시지 없이 증상으로 나타나요. 메모리가 크거나, 느려지거나, 앞 내용을 모르거나예요. 오류가 나는 것은 긴 글을 한 번에 붙인 때뿐이에요. 증상이 보이면 ollama ps를 먼저 봐요. SIZE, PROCESSOR, CONTEXT 세 칸이면 까닭을 거의 찾을 수 있어요.", fs=28, rowh=98)
d.recap([("메모리를 어림할 때", "파일 + 칸 수", "ollama ls의 SIZE + context_gb(칸 수)", WT), ("실제로 확인할 때", "ollama ps", "SIZE, PROCESSOR, CONTEXT", WT), ("칸 수를 바꿀 때", "num_ctx", "/set parameter num_ctx 8192", CTX),
         ("설정을 볼 때", "/show parameters", "User defined가 내가 바꾼 값", CTX), ("받기 전에 크기를 볼 때", "B 숫자 × 0.65", "Q4_K_M 파일의 어림", MOE), ("빠르기를 잴 때", "--verbose", "맨 아래 eval rate", OK)],
        "칸 수와 말투를 묶어 우리 쇼핑몰용 모델 이름으로 저장하고, 다른 실행 도구도 골라 봐요.",
        "오늘 한 일을 언제 쓰는지로 모았어요. 받기 전에는 B 숫자에 0.65를 곱해 파일 크기를 어림해요. 받은 뒤에는 파일 크기에 컨텍스트 메모리를 더해 보고, 켠 다음 ollama ps로 확인해요. 넘치면 num_ctx부터 줄여요. 다음 강의에서는 매번 /set을 치지 않도록 설정을 파일에 적어 저장해요.")
d.cheatsheet("내 컴퓨터에 맞는 크기", ("명령", WT, [("ollama ls", "파일 크기. 가중치가 쓸 메모리"), ("ollama ps", "실제 메모리, CPU와 GPU, 칸 수"), ("/set parameter num_ctx 4096", "이 대화의 칸 수 정하기"), ("/show parameters", "지금 설정 보기"), ("--verbose", "답 아래에 시간과 빠르기"), ("ollama stop 이름", "메모리에서 내리기")]),
             ("셈과 이름", CTX, [("4,096칸", "qwen3 4b에서 0.6GB"), ("16,384칸", "2.4GB. 칸이 네 배면 네 배"), ("Q4", "10억 개에 0.6~0.7GB"), ("Q8", "10억 개에 1.1GB쯤"), ("30b-a3b", "메모리는 30B, 계산은 3B"), ("모델 몫", "내 메모리의 절반에서 시작")]),
             "한 장 요약이에요. 왼쪽은 확인하는 명령, 오른쪽은 어림할 때 쓰는 숫자예요. 0.6GB와 2.4GB는 qwen3 4b의 값이라 다른 모델은 다시 셈해요.", kw=(400, 210))

ORDER = ["cover", "toc", "big41", "two", "one_token", "code_fn", "code_run", "ps_two", "default", "set_ctx", "after", "long", "round", "files", "per_b", "mine", "pick", "moe", "verbose", "monday", "split", "j_small", "j_long", "trouble", "recap", "cheatsheet"]
d.finish(ORDER, [("Lightbulb", WT, "들어가기", "big41", "two"), ("Code", OR, "컨텍스트가 쓰는 메모리", "one_token", "ps_two"), ("Settings", BL, "num_ctx 바꾸기", "default", "long"), ("Database", PUR, "양자화 Q4와 Q8", "round", "per_b"), ("Search", GR, "크기 고르기", "mine", "verbose"), ("Warning", RED, "함정과 실제 상황", "monday", "j_long")],
         "여섯 파트예요. 2.5GB 파일이 메모리를 41.5GB 쓴 일로 시작해서, 그 까닭을 곱셈으로 셈해요. 칸 수를 직접 바꿔 보고, 압축 정도가 다른 파일을 견줘요. 그다음 내 컴퓨터에 맞는 조합을 고르고, 너무 작은 모델이 틀리는 장면과 실제 일 두 가지를 봐요.")
