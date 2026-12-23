"""Generates every slide of "모델 비교하고 고르기" (로컬 모델 골라 쓰기 3강) and slides/deck.json.

Story: three models could sort our shop's questions. A leaderboard cannot say which, so we measure. Part 1 shows the gap
on our own 40 questions. Part 2 cuts candidates without running anything. Part 3 measures them under one set of
conditions. Part 4 reads the table: file size is not memory, where each one fails, and whether 6 against 2 could be luck.
Part 5 is what makes a comparison unfair. Part 6 picks and writes the choice down.

Every number comes from src/result-*.json and tools/out, measured with tools/gen_responses.py on Ollama 0.40.25.

Layout rules (Stageshow, github.com/benjitaylor/skills): one focal object a slide, words sit on the object, one caption
line. One color a model: 4b teal, 2b blue, 0.8b orange; right green, wrong red. Highlights come from
tools/HIGHLIGHT.md. No typing effect.
Usage: python3 tools/gen.py slides
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from llmdeck import *  # noqa: E402,F403

d = Deck(sys.argv[1], "모델 비교하고 고르기", subject="로컬 모델 골라 쓰기", n=3, created="2026-12-23T08:00:00Z")
O = lambda k: read_out(HERE, k)  # noqa: E731
SRC = os.path.join(HERE, "..", "src")
A, B, C_, OK, ERR = TEAL, BL, OR, GR, RED
RUNN = " 숫자는 2026년 12월 23일에 M1 Max Mac의 Ollama 0.40.25로 실제로 잰 값이에요."


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return json.load(f)


cases = load("cases.json")
RES = [load(f"result-{n}.json") for n in ("qwen3-4b-instruct-2507-q4_K_M", "qwen3.5-2b", "qwen3.5-0.8b")]
NAMES = ["qwen3 4b", "qwen3.5 2b", "qwen3.5 0.8b"]
COLS = [A, B, C_]
RIGHT = [r["right"] for r in RES]
hits = [[a == c["answer"] for a, c in zip(r["answers"], cases)] for r in RES]
EASY = [sum(h[:20]) for h in hits]
HARD = [sum(h[20:]) for h in hits]
assert RIGHT == [33, 29, 22] and EASY == [19, 19, 15] and HARD == [14, 10, 7], (RIGHT, EASY, HARD)
assert "기타" not in RES[2]["answers"]


def src(name, start, end=None):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        t = f.read().rstrip("\n")
    i = t.index(start)
    return t[i:t.index(end, i) if end else len(t)].rstrip("\n")


def term(sid, rows, y=200, fs=30, title="터미널", lh=1.7, x=96, w=1728):
    return Term(x, y, w, rows, fs=fit_fs(rows, w, fs), title=title, sid=sid, lh=lh)


def put(x, y, w, text, size=32, color=INK, weight=700, order=None, align="left"):
    return p(f"position:absolute;left:{x}px;top:{y}px;width:{w}px;font-size:{size}px;font-weight:{weight};line-height:1.45;color:{color};text-align:{align};word-break:keep-all", text, rise(order))


def bars(y, rows, top, unit="", gap=150, h=76, x=470, w=1080):
    """rows: (name, value, color). One bar a row, the value at its end."""
    o = []
    for k, (n, v, c) in enumerate(rows):
        yy = y + k * gap
        bw = max(8, int(w * v / top))
        o.append(put(96, yy + 14, 360, n, 34, c, 700, k + 1))
        o.append(f'<div{rise(k + 1)} style="position:absolute;left:{x}px;top:{yy}px;width:{bw}px;height:{h}px;background:{c};border-radius:8px"></div>')
        o.append(put(x + bw + 24, yy + 8, 320, f"{v}{unit}", 42, c, 800, k + 1))
    return o


# ===== cover
art = []
for k, (n, v, c) in enumerate(zip(NAMES, RIGHT, ("#5FD3D9", "#8DB4FF", "#F2B66D"))):
    art.append(p(f"position:absolute;left:1120px;top:{300 + k * 150}px;font-size:32px;font-weight:700;color:{c};white-space:nowrap", n, fade(k + 1)))
    art.append(f'<div{fade(k + 1)} style="position:absolute;left:1120px;top:{352 + k * 150}px;width:{v * 13}px;height:44px;background:{c};border-radius:6px"></div>')
    art.append(p(f"position:absolute;left:{1140 + v * 13}px;top:{346 + k * 150}px;font-size:38px;font-weight:800;color:{c};white-space:nowrap", f"{v}/40", fade(k + 1)))
d.cover(["모델 비교하고", "고르기"], ["우리 가게 문의 40개로", "세 모델을 재고 하나를 골라요"], art,
        "오늘은 모델 셋을 같은 문의로 재고 하나를 골라요. 순위표의 점수가 아니라 우리 가게 문의에서 몇 개를 맞히는지, 얼마나 빠른지, 메모리를 얼마나 쓰는지를 한 표에 적어요. 그리고 왜 골랐는지를 카드 한 장으로 남겨요. LLM API와 프롬프팅 6강의 평가셋을 이어서 써요." + RUNN)

# ===== part 1
o = d.page("gap", "1. 들어가기", "같은 문의 40개인데 맞힌 수가 33개에서 22개까지 갈려요")
o += bars(240, list(zip(NAMES, RIGHT, COLS)), 40, "개")
o.append(caption(740, "셋 다 작고 한국어를 써요. 이름과 크기만 보고는 이 차이를 알 수 없어요.", 4))
o.append(caption(794, "가게 문의를 배송, 교환, 결제, 기타로 나눈 결과예요.", 4, color=GRAY, size=26))
d.save("gap", o, "맞힌 수가 이렇게 달라요. 같은 문의 40개를 같은 부탁 글로 물었어요. qwen3 4b는 33개, qwen3.5 2b는 29개, qwen3.5 0.8b는 22개를 맞혔어요. 새로 나온 모델이 늘 더 잘하는 것도 아니에요. 3.5가 3보다 새 모델인데 이 일에서는 덜 맞혔어요. 크기가 다르니 버전끼리 견준 것은 아니에요. 우리 일로 재 보기 전에는 알 수 없다는 뜻이에요." + RUNN, part=("p1", "들어가기"))

o = d.page("big", "1. 들어가기", "후보를 줄이고, 재고, 적어 둬요")
for k, (n, s_, c) in enumerate((("1 줄이기", "못 쓰는 모델을 빼요", GRAY), ("2 재기", "같은 문의로 돌려요", B), ("3 읽기", "표와 틀린 문의를 봐요", A), ("4 적기", "고른 이유를 남겨요", OK))):
    o.append(nbox(96 + k * 444, 340, 396, 200, n, c, s_, order=k + 1, fs=44, mono=False))
    if k:
        o.append(arrow(96 + k * 444 - 44, 440, 96 + k * 444 - 6, 440, GRAY, k + 1, 6, 16))
o.append(caption(640, "1번은 모델을 받지 않고 할 수 있어요. 받을 것은 두세 개로 줄여요.", 5))
d.save("big", o, "순서는 넷이에요. 먼저 돌려 보지 않아도 뺄 수 있는 모델을 빼요. 남은 두세 개만 받아서 같은 문의로 재요. 맞힌 수만 보지 않고 어떤 문의를 틀렸는지도 봐요. 마지막으로 고른 이유를 적어요. 석 달 뒤에 새 모델이 나오면 그 기록을 꺼내서 같은 방법으로 다시 재요.")

# ===== part 2
o = d.page("board", "2. 후보 줄이기", "순위표는 우리 문의를 재지 않았어요")
R = [["말", "영어가 중심, 한국어는 따로", "한국어 가게 문의"], ["모델", "압축하지 않은 큰 원본이 많아요", "압축해서 내려받은 파일"], ["하는 일", "수학, 코드, 지식 문제", "네 가지로 나누기"], ["컴퓨터", "인터넷 너머의 서버", "내 노트북"]]
o.append(table(96, 210, 1728, [("", 300), ("순위표", 740), ("우리가 쓸 때", 688)], R, fs=36, rowh=122, colors={(k, 2): A for k in range(4)}, attrs=STAGGER(1, 110)))
o.append(caption(870, "순위표에서는 받아 볼 후보만 골라요. 1등을 고르는 일은 직접 재서 해요.", 2))
d.save("board", o, "순위표가 쓸모없다는 말이 아니에요. 재는 것이 우리와 달라요. 예를 들어 Artificial Analysis의 지수는 영어 문제가 중심이고 한국어 점수는 따로 보여 줘요. 순위표에 오른 모델은 압축하지 않은 원본인 경우가 많은데 우리는 압축한 파일을 받아요. 문제도 수학이나 코드가 많아요. 그래서 순위표는 후보를 찾을 때 쓰고, 고를 때는 우리 문의로 재요.", part=("p2", "후보 줄이기"))

o = d.page("filter", "2. 후보 줄이기", "돌려 보기 전에 네 가지로 먼저 빼요")
R = [["종류", "글을 받고 글로 답하나요", "임베딩 모델"], ["라이선스", "가게에서 써도 되나요", "EXAONE 4.5 (상업 이용 금지)"], ["메모리", "내 컴퓨터에 들어가나요", "gpt-oss:20b (파일만 14GB)"], ["말", "한국어를 지원하나요", "지원 언어에 한국어가 없는 모델"]]
o.append(table(96, 210, 1728, [("볼 것", 300), ("묻는 말", 640), ("여기서 빠지는 예", 788)], R, fs=36, rowh=122, colors={(k, 2): ERR for k in range(4)}, attrs=STAGGER(1, 110)))
o.append(caption(870, "하나라도 안 되면 점수가 높아도 쓸 수 없어요. 우리 가게는 메모리를 8GB까지 쓰기로 했어요.", 2))
d.save("filter", o, "받기 전에 뺄 수 있는 것부터 빼요. 종류가 맞지 않으면 아무리 좋아도 못 써요. 라이선스는 로컬 LLM 시작하기 2강에서 읽는 법을 배웠어요. EXAONE 4.5는 한국 회사가 낸 모델이지만 라이선스가 상업 이용을 금지해서 가게 일에는 못 써요. 메모리는 3강에서 셈했어요. 우리는 노트북 메모리 가운데 8GB까지만 모델에 주기로 정했어요. 이 네 가지는 표를 읽기만 하면 돼요.")

o = d.page("three", "2. 후보 줄이기", "남은 셋은 라이선스가 같고 크기가 달라요")
R = [["qwen3:4b-instruct-2507-q4_K_M", "4.0B", "Q4_K_M", "2.5GB"], ["qwen3.5:2b", "2.2B", "mxfp8", "3.1GB"], ["qwen3.5:0.8b", "0.85B", "mxfp8", "1.2GB"]]
o.append(table(96, 220, 1728, [("이름", 760), ("숫자 개수", 300), ("압축", 334), ("받는 크기", 334)], R, fs=36, rowh=130, colors={(0, 0): A, (1, 0): B, (2, 0): C_, (1, 3): ERR}, mono_cols=(0, 2), attrs=STAGGER(1, 120)))
o.append(caption(800, "2b가 4b보다 파일이 커요. 숫자 하나를 덜 압축해서 담았기 때문이에요.", 2))
o.append(caption(854, "셋 다 Apache 2.0이에요. qwen3.5는 이 Mac에서 받은 파일이고, 다른 컴퓨터에서는 압축이 다를 수 있어요.", 2, color=GRAY, size=26))
d.save("three", o, "후보는 셋이에요. 지금까지 쓰던 qwen3 4b와 1강에서 받은 qwen3.5 2b, 그리고 가장 작은 0.8b예요. 표를 보면 이상한 점이 있어요. 2b가 4b보다 파일이 커요. 숫자의 개수는 절반쯤인데 하나하나를 덜 압축해서 담았어요. 그래서 이름의 b만 보고 가볍다고 짐작하면 틀려요. 셋 다 Apache 2.0이라 가게에서 써도 돼요. 라이선스는 ollama show에서 읽었어요.")

# ===== part 3
o = d.page("same", "3. 같은 조건으로 재기", "모델 이름만 바꾸고 나머지는 모두 같게 둬요")
R = [["문의와 정답", "cases.json 40개"], ["부탁 글", "RULES 하나"], ["답의 모양", "format, 네 분류"], ["옵션", "temperature 0, num_ctx 4096, 생각 글 끔"], ["컴퓨터", "한 번에 모델 하나만"]]
o.append(table(96, 210, 1080, [("같게 둘 것", 400), ("이번에 쓴 값", 680)], R, fs=34, rowh=112, attrs=STAGGER(1, 90)))
o.append(nbox(1264, 300, 560, 200, "model=", B, "바꾸는 것은 이것 하나", order=2, fs=52))
o.append(put(1264, 540, 560, "두 가지를 함께 바꾸면 무엇 때문에 달라졌는지 몰라요.", 32, INK, 700, 3))
d.save("same", o, "공정하게 재려면 하나만 바꿔요. 바꾸는 것은 모델 이름이에요. 문의와 부탁 글, 답의 모양, 옵션은 모두 같게 둬요. 모델마다 부탁 글을 다르게 쓰면 모델이 좋은지 부탁 글이 좋은지 알 수 없어요. 컴퓨터에서도 한 번에 모델 하나만 켜요. 둘이 함께 켜 있으면 메모리와 속도를 나눠 써요. 문의 40개는 쉬운 것 20개와 헷갈리는 것 20개예요.", part=("p3", "같은 조건으로 재기"))

o = d.page("ask", "3. 같은 조건으로 재기", "문의 하나를 묻고 걸린 시간을 함께 받아요")
c = Code(96, 196, 1728, src("compare.py", "    start = time.perf_counter()\n    response", "    try:"), title="compare.py · ask()", fs=29, sid="ask", path="~/llm-cafe")
o += [c.html(), c.mark(1, c.find("model=model"), "model=model", B), c.tag(1, c.find("model=model"), "바꾸는 것", B), c.box(2, c.find("format=SHAPE"), "format=SHAPE", A), c.under(2, c.find("think=False"), "think=False", A), c.mark(3, c.find("seconds ="), "seconds", OK), c.mark(4, c.find("speed ="), "response.eval_count / (response.eval_duration", C_)]
o.append(caption(196 + c.h + 40, "eval_count는 만든 토큰 수, eval_duration은 걸린 시간(10억분의 1초)이에요.", 5))
d.save("ask", o, "compare.py에서 문의 하나를 묻는 부분이에요. ollama.chat의 모양은 그대로예요. 부르기 전과 후의 시각을 빼서 걸린 초를 구해요. 초당 토큰은 Ollama가 답과 함께 돌려주는 값으로 셈해요. eval_count는 만든 토큰 수고 eval_duration은 만드는 데 걸린 시간이에요. 단위가 10억분의 1초라 10억으로 나눠요. 로컬 LLM 시작하기 3강에서 --verbose로 본 eval rate와 같은 값이에요.")

o = d.page("measure", "3. 같은 조건으로 재기", "첫 호출은 따로 재고, 나머지는 가운뎃값을 써요")
c = Code(96, 196, 1728, src("compare.py", "    start = time.perf_counter()\n    ask(model", "    return {\n        \"model\""), title="compare.py · measure()", fs=30, sid="measure", path="~/llm-cafe")
o += [c.html(), c.mark(1, c.find('ask(model, "안녕'), 'ask(model, "안녕하세요")', C_), c.tag(1, c.find('ask(model, "안녕'), "모델을 불러오는 호출", C_), c.mark(2, c.find("rows ="), "for case in cases", B), c.under(3, c.find("memory ="), "ollama.ps()", A)]
y = 196 + c.h + 46
for k, (n, s_, c2) in enumerate((("불러오기", "2.3초", C_), ("문의 1", "0.3초", B), ("문의 2", "0.3초", B), ("문의 3", "0.3초", B))):
    o.append(nbox([96, 800, 1144, 1488][k], y, [680, 320, 320, 336][k], 130, n, c2, s_, order=4, fs=32, mono=False))
o.append(caption(y + 176, "섞어서 평균을 내면 한 번뿐인 불러오기가 모든 문의를 느려 보이게 해요.", 5))
d.save("measure", o, "모델을 처음 부르면 파일을 메모리에 올리느라 오래 걸려요. 그래서 인사말을 먼저 보내 불러오는 시간을 따로 재요. 그다음 문의 40개를 재요. 걸린 시간은 가운뎃값을 써요. 컴퓨터가 잠깐 바빠서 하나가 유난히 오래 걸려도 가운뎃값은 잘 흔들리지 않아요. 메모리는 ollama.ps로 읽어요. 터미널의 ollama ps와 같은 값이에요. 그림의 2.3초는 세 번 잰 것 가운데 가장 오래 걸린 값이에요.")

o = d.page("run", "3. 같은 조건으로 재기", "모델을 하나씩 돌려요")
rows = []
for k, (n, r) in enumerate(zip(("qwen3:4b-instruct-2507-q4_K_M", "qwen3.5:2b", "qwen3.5:0.8b"), ("01", "02", "03"))):
    body = O(f"186-{r}").split("\n")[1].strip().split("  ")
    rows += [("cmd", f"uv run compare.py {n}"), ("out", "  " + "  ".join(body[:3])), ("out", "  " + "  ".join(body[3:]))]
t = term("run", rows, fs=33)
o += [t.html()] + [t.mark(k + 1, 1 + k * 3, f"{RIGHT[k]}/40", COLS[k]) for k in range(3)]
o.append(caption(200 + t.h + 40, "형식 오류는 셋 다 0개예요. format으로 모양을 막아 두었어요.", 4))
d.save("run", o, "세 모델을 차례로 돌렸어요. 하나에 30초가 안 걸렸어요. 앞 모델이 메모리에 남아 있으면 ollama stop으로 내리고 다음 모델을 재요. 맞힌 수가 먼저 보이지만 뒤의 숫자도 봐요. 형식 오류는 셋 다 0개예요. format으로 분류 이름을 막아 뒀기 때문이에요. 결과는 result로 시작하는 JSON 파일에도 저장돼요. 다음 장에서 이 파일로 표를 만들어요. 측정하는 동안 컴퓨터에서 다른 일도 돌고 있었어요." + RUNN)

# ===== part 4
RUNS = [[r["seconds"], r["speed"], r["memory"], r["load"]] for r in RES]
o = d.page("tab", "4. 결과 읽기", "한 표에 놓으면 무엇을 주고받는지 보여요")
R = [["맞힌 문의"] + [f"{v}/40" for v in RIGHT], ["쉬운 문의 20개"] + [str(v) for v in EASY], ["헷갈리는 문의 20개"] + [str(v) for v in HARD], ["문의 하나"] + [f"{r['seconds']:.2f}초" for r in RES], ["초당 토큰"] + [str(r["speed"]) for r in RES], ["메모리"] + [f"{r['memory']}GB" for r in RES]]
o.append(table(96, 200, 1728, [("", 480), (NAMES[0], 416), (NAMES[1], 416), (NAMES[2], 416)], R, fs=36, rowh=102, colors={(0, 1): OK, (2, 1): OK, (3, 3): OK, (4, 3): OK, (5, 3): OK, (0, 3): ERR, (5, 2): ERR}, attrs=STAGGER(1, 100)))
o.append(caption(950, "가장 많이 맞힌 모델과 가장 빠른 모델이 달라요. 셋 다 1초 안에 답해요.", 2))
d.save("tab", o, "표로 모았어요. 맞힌 수는 4b가, 속도는 0.8b가 앞서요. 쉬운 문의에서는 4b와 2b가 똑같이 19개를 맞혔어요. 차이는 헷갈리는 문의에서 났어요. 그러니 쉬운 문의만 모아 재면 둘이 같다고 잘못 말하게 돼요. 속도는 셋 다 1초 안이에요. 직원이 문의를 하나씩 받는 가게라면 0.1초와 0.3초의 차이는 느끼기 어려워요. 무엇이 중요한지는 일이 정해요." + RUNN, part=("p4", "결과 읽기"))

o = d.page("mem", "4. 결과 읽기", "받는 크기가 작아도 메모리는 비슷할 수 있어요")
o.append(put(470, 206, 500, "연한 막대 = 받는 크기, 진한 막대 = 메모리", 26, GRAY))
for k, (n, f_, m_, c) in enumerate(zip(NAMES, (2.5, 3.1, 1.2), [r["memory"] for r in RES], COLS)):
    yy = 270 + k * 190
    o.append(put(96, yy + 30, 360, n, 34, c, 700, k + 1))
    for j, (v, op) in enumerate(((f_, .35), (m_, 1))):
        o.append(f'<div{rise(k + 1)} style="position:absolute;left:470px;top:{yy + j * 64}px;width:{int(v * 200)}px;height:52px;background:{c};opacity:{op};border-radius:8px"></div>')
        o.append(put(470 + int(v * 200) + 20, yy + j * 64 - 2, 220, f"{v}GB", 34, c if j else GRAY, 800, k + 1))
o.append(caption(860, "0.8b는 파일이 1.2GB인데 3.0GB를 써요. 메모리는 셈하지 말고 ollama ps로 재요.", 4))
d.save("mem", o, "파일 크기로 메모리를 짐작하면 틀려요. 0.8b는 받는 크기가 1.2GB로 4b의 절반도 안 돼요. 그런데 켜 두면 3.0GB라 4b의 3.2GB와 비슷해요. 2b는 4.9GB로 가장 많이 써요. 세 번 재면 2b는 4.7에서 4.9GB 사이에서 달라졌어요. 로컬 LLM 시작하기 3강의 곱셈은 qwen3 4b의 층 수로 한 셈이라 다른 모델에는 그대로 맞지 않아요. 그래서 실제로 켜고 ollama ps로 봐요." + RUNN)

o = d.page("diff", "4. 결과 읽기", "0.8b는 기타를 한 번도 고르지 않았어요")
pick = [l for l in O("186-06").split("\n") if "영업시간" in l or "주차" in l or "디카페인" in l or "배송비가" in l]
t = term("diff", [("cmd", "uv run diff.py result-qwen3-4b-instruct-2507-q4_K_M.json result-qwen3.5-0.8b.json")] + [("out", l) for l in pick] + [("dim", "… (줄였어요)"), ("ok", O("186-06").split("\n")[-1].replace("qwen3:4b-instruct-2507-q4_K_M", "qwen3:4b-instruct-2507-q4_K_M"))], fs=31)
o += [t.html()] + [t.mark(1, 1 + k, "/ " + l.split(" / ")[1].split(" · ")[0], ERR) for k, l in enumerate(pick)]
y = 200 + t.h + 40
R = [["정답이 기타인 문의", "10개", "8개", "6개", "0개"]]
o.append(table(96, y, 1728, [("", 520), ("문의 수", 280), (NAMES[0], 310), (NAMES[1], 310), (NAMES[2], 308)], R, fs=36, rowh=100, colors={(0, 4): ERR, (0, 2): OK}, attrs=STAGGER(2)))
o.append(caption(y + 240, "맞힌 수만 보면 놓쳐요. 틀린 문의를 읽어야 어떤 실수인지 알아요.", 3))
d.save("diff", o, "diff.py는 두 모델이 다르게 답한 문의만 보여 줘요. 가운데 빗금의 왼쪽이 4b, 오른쪽이 0.8b의 답이에요. 영업시간을 묻는데 배송이라고 해요. 모아 보니 정답이 기타인 문의 10개를 하나도 못 맞혔고, 40개 가운데 기타라고 답한 적이 한 번도 없어요. 기타가 배송이나 교환 담당에게 섞여 들어가면 담당자가 다시 골라내야 해요. 22개라는 숫자만 봤다면 이 버릇을 몰랐을 거예요." + RUNN)
etc = [sum(h and c["answer"] == "기타" for h, c in zip(hh, cases)) for hh in hits]
assert etc == [8, 6, 0], etc

o = d.page("coin", "4. 결과 읽기", "6 대 2는 우연일 수 있고, 12 대 1은 드물어요")
L = [l.split(": ") for l in O("186-11").split("\n")]
o.append(put(96, 206, 1700, "두 모델의 답이 갈린 문의에서, 한쪽만 맞힌 수를 견줘요", 32, SUB))
R = [["4b와 2b", "6 대 2", "8번 던져 한쪽이 6번 이상", L[0][1]], ["2b와 0.8b", "9 대 2", "11번 던져 한쪽이 9번 이상", L[1][1]], ["4b와 0.8b", "12 대 1", "13번 던져 한쪽이 12번 이상", L[2][1]]]
o.append(table(96, 270, 1728, [("견준 모델", 360), ("한쪽만 맞힘", 340), ("동전으로 바꾸면", 640), ("우연히 나올 비율", 388)], R, fs=36, rowh=124, colors={(0, 3): ERR, (1, 3): OR, (2, 3): OK}, attrs=STAGGER(1, 130)))
o.append(caption(820, "4b가 2b보다 낫다고 하려면 문의가 더 필요해요. 0.8b보다 낫다는 말은 해도 돼요.", 2))
o.append(why("실력이 같은 두 모델도 문의 몇 개는 운으로 갈려서, 차이의 크기를 견줄 기준이 필요해요", 3))
d.save("coin", o, "33개와 29개의 차이가 진짜일까요. 두 모델이 함께 맞히거나 함께 틀린 문의는 누가 나은지 알려 주지 않아요. 한쪽만 맞힌 문의만 세요. 4b만 맞힌 문의가 6개, 2b만 맞힌 문의가 2개예요. 실력이 같다면 이 8개는 동전 던지기와 같아요. 동전을 8번 던져 한쪽이 6번 넘게 나오는 일은 열에 셋쯤 있어요. 흔한 일이에요. 그래서 4b가 낫다고 아직 말하지 못해요. 12 대 1은 천 번에 네 번쯤이라 우연으로 보기 어려워요. coin.py로 10만 번 흉내 내어 셌어요.")
assert L[0][1] == "28.6%" and L[2][1] == "0.4%"

# ===== part 5
o = d.page("think", "5. 불공평한 비교", "생각 글을 켠 채 재면 같은 모델이 50배쯤 느려요")
T7 = O("186-07").split("\n")
t = term("think", [("cmd", "uv run fair.py qwen3.5:2b"), ("ok", T7[0]), ("err", T7[1])], fs=40, lh=1.9)
s0, s1 = [float(l.split("문의 하나 ")[1].split("초")[0]) for l in T7]
o += [t.html(), t.mark(1, 1, f"{s0:.2f}초", OK), t.mark(2, 2, f"{s1:.2f}초", ERR), t.under(3, 2, "648토큰", ERR)]
y = 200 + t.h + 50
o.append(table(96, y, 1728, [("", 640), ("생각 글 끔", 544), ("생각 글 켬", 544)], [["qwen3.5 2b", f"{s0:.2f}초", f"{s1:.2f}초"], ["qwen3 4b instruct", "0.44초", "0.43초"]], fs=36, rowh=104, colors={(0, 2): ERR}, attrs=STAGGER(4)))
o.append(caption(y + 350, "4b는 생각 글을 안 쓰는 모델이라 그대로예요. 기본값으로 재면 두 모델의 조건이 달라져요.", 5))
d.save("think", o, "같은 모델인데 시간이 이렇게 달라요. qwen3.5는 생각 글이 기본으로 켜져 있어요. 끄지 않고 재면 문의 하나에 9초가 넘어요. 답은 짧은데 앞에 생각 글을 600토큰 넘게 썼어요. qwen3 4b instruct는 생각 글을 쓰지 않는 모델이라 차이가 없어요. 두 모델을 기본값 그대로 견주면 한쪽만 생각 글을 쓰는 셈이에요. 처음에는 토큰 상한 없이 켰다가 문의 하나가 8분 넘게 안 끝나서 멈췄어요. 그래서 num_predict로 1000토큰까지만 쓰게 했어요. 생각 글을 켜면 더 잘 맞히는지는 이번에 재지 않았어요." + RUNN, part=("p5", "불공평한 비교"))
assert 40 < s1 / s0 < 65, s1 / s0
assert O("186-08").split("\n")[0].split("하나 ")[1].startswith("0.44초") and "0.43초" in O("186-08")

o = d.page("noise", "5. 불공평한 비교", "세 번 재니 맞힌 수는 같고 속도는 흔들렸어요")
R = [["qwen3 4b", "33, 33, 33", "0.32, 0.33, 0.32초", "1.2, 2.3, 1.8초"], ["qwen3.5 2b", "29, 29, 29", "0.20, 0.24, 0.17초", "1.0, 3.3, 0.9초"], ["qwen3.5 0.8b", "22, 22, 22", "0.10, 0.12, 0.11초", "4.5, 1.5, 0.6초"]]
for k, r in enumerate(RES):  # the first of the three numbers is the run saved in src
    assert R[k][2].startswith(f"{r['seconds']:.2f}") and R[k][3].startswith(str(r["load"]))
o.append(table(96, 220, 1728, [("", 360), ("맞힌 문의", 400), ("문의 하나", 520), ("불러오기", 448)], R, fs=36, rowh=128, colors={(k, 0): COLS[k] for k in range(3)} | {(k, 3): ERR for k in range(3)}, attrs=STAGGER(1, 120)))
o.append(caption(800, "불러오기는 여덟 배 가까이 달라지기도 했어요. 속도는 여러 번 재고 범위로 적어요.", 2))
o.append(caption(854, "다른 프로그램이 돌던 컴퓨터예요. 조용한 컴퓨터에서는 덜 흔들려요.", 2, color=GRAY, size=26))
d.save("noise", o, "같은 측정을 세 번 했어요. temperature가 0이고 조건이 같아서 맞힌 수는 세 번 모두 같았어요. 속도는 달라요. 특히 불러오기는 0.8b에서 4.5초였다가 0.6초가 됐어요. 디스크에서 읽었는지, 방금 읽은 것이 남아 있었는지, 다른 프로그램이 바빴는지에 따라 달라져요. 그러니 한 번 잰 속도로 0.1초 차이를 말하지 않아요. 쓸 컴퓨터에서 여러 번 재고 범위로 적어요." + RUNN)

o = d.page("leak", "5. 불공평한 비교", "문의를 보고 고친 부탁 글은 새 문의로 재요")
o.append(nbox(96, 230, 520, 170, "고치는 문의 20개", B, "틀린 것을 보고 부탁 글을 고쳐요", order=1, fs=38, mono=False))
o.append(arrow(632, 315, 684, 315, GRAY, 1, 6, 16))
o.append(nbox(700, 230, 520, 170, "부탁 글 정하기", GRAY, "세 모델에 똑같이 써요", order=2, fs=38, mono=False))
o.append(arrow(1236, 315, 1288, 315, GRAY, 2, 6, 16))
o.append(nbox(1304, 230, 520, 170, "채점하는 문의 20개", OK, "고칠 때 보지 않은 문의", order=3, fs=38, mono=False))
R = [["한 모델이 틀린 문의만 보고 고쳐요", "그 모델에 유리한 부탁 글이 돼요"], ["같은 문의로 다시 채점해요", "외워 맞힌 것인지 알 수 없어요"]]
o.append(table(96, 480, 1728, [("이렇게 하면", 864), ("생기는 일", 864)], R, fs=36, rowh=112, colors={(k, 1): ERR for k in range(2)}, attrs=STAGGER(4, 110)))
o.append(caption(880, "오늘은 부탁 글을 고치지 않고 40개로 한 번에 쟀어요.", 5))
d.save("leak", o, "점수를 올리려고 부탁 글을 고치고 싶어져요. 고쳐도 돼요. 다만 고칠 때 본 문의로 채점하면 점수가 부풀어요. 2강에서 기준을 고를 때도 같은 이야기를 했어요. 문의를 둘로 나눠서 한쪽으로 고치고, 안 본 쪽으로 채점해요. 또 한 모델이 틀린 문의만 보고 고치면 그 모델에 유리한 부탁 글이 돼요. 고친 부탁 글은 세 모델에 똑같이 써요. 오늘은 부탁 글을 고치지 않았어요.")

# ===== part 6
o = d.page("card", "6. 고르고 적기", "고른 이유와 버린 이유를 한 장에 적어요")
R = [["할 일", "문의를 배송, 교환, 결제, 기타로 나누기"], ["고른 모델", "qwen3:4b-instruct-2507-q4_K_M"], ["잰 값", "33/40, 문의 하나 0.32초, 메모리 3.2GB"], ["버린 이유", "2b는 29/40에 4.9GB, 0.8b는 기타를 못 골라요"], ["남은 걱정", "헷갈리는 문의 20개 중 6개를 틀려요. 직원이 봐요"], ["다시 볼 날", "2027-03-23, 또는 문의 종류가 늘 때"]]
o.append(table(96, 200, 1728, [("choice.md", 360), ("2026-12-23 · Ollama 0.40.25 · M1 Max", 1368)], R, fs=34, rowh=104, colors={(1, 1): A, (3, 1): ERR, (5, 1): OR}, attrs=STAGGER(1, 100)))
o.append(caption(960, "새 모델이 나오면 같은 문의로 재고 이 카드와 견줘요.", 2))
d.save("card", o, "마지막으로 선택 기록을 적어요. 우리는 qwen3 4b를 골랐어요. 가장 많이 맞혔고 메모리는 2b보다 적게 써요. 앞에서 본 것처럼 2b와의 차이는 우연일 수도 있어요. 그래도 덜 맞히면서 메모리를 더 쓰는 쪽을 고를 까닭은 없어요. 버린 이유와 남은 걱정까지 적어 둬요. 몇 달 뒤에 왜 이 모델이냐고 물으면 이 카드를 보여 줘요. 다시 볼 날도 적어요. 모델은 계속 새로 나와요.", part=("p6", "고르고 적기"))

o = d.page("jobs", "6. 고르고 적기", "일이 바뀌면 고르는 모델도 바뀌어요")
R = [["문의 분류", "많이 맞히기", "qwen3 4b", "직원이 틀린 분류를 고쳐요"], ["영수증 사진 읽기", "사진을 받기", "qwen3.5 2b", "4b는 사진을 못 받아요"], ["애매한 문의 넘기기", "확률을 받기", "d3 2b", "같은 40개에서 4b처럼 33개를 맞혔어요"], ["글자 치는 동안 제안", "빨리 답하기", "다시 재요", "0.8b도 후보예요. 그 일의 문제로 재요"]]
o.append(table(96, 210, 1728, [("할 일", 420), ("먼저 볼 것", 340), ("고른 모델", 300), ("까닭", 668)], R, fs=33, rowh=126, colors={(0, 2): A, (1, 2): B, (2, 2): MAG, (3, 2): OR}, attrs=STAGGER(1, 110)))
o.append(caption(880, "점수가 낮은 모델이 다른 일에서는 맞을 수 있어요. 일마다 카드를 따로 써요.", 2))
d.save("jobs", o, "가장 좋은 모델 하나는 없어요. 문의 분류에는 4b를 골랐지만 영수증 사진은 4b가 받지도 못해요. 1강에서 쓴 2b가 맡아요. 애매한 문의를 직원에게 넘기려면 확률이 필요하니 2강의 decision 모델이 맞아요. 2강에서 같은 문의 40개로 쟀을 때 4b와 똑같이 33개를 맞혔어요. 글자를 치는 동안 제안을 보여 주는 일이라면 속도가 먼저라 0.8b도 후보예요. 다만 그 일에 맞는 문제를 새로 만들어 재야 해요.")

d.trouble([["순위표 1등인데 우리 문의를 틀려요", "순위표가 다른 문제를 쟀어요", "우리 평가셋으로 재요"], ["잴 때마다 속도가 달라요", "다른 프로그램이 함께 돌아요", "여러 번 재고 범위로 적어요"], ["한 모델만 수십 배 느려요", "생각 글이 켜져 있어요", "think=False로 맞춰요"], ["첫 문의만 오래 걸려요", "모델을 불러오는 시간이에요", "첫 호출을 따로 재요"],
           ["model '…' not found", "모델을 받지 않았어요", "ollama pull 이름"], ["답이 끝없이 이어져요", "토큰 상한이 없어요", "num_predict를 정해요"]],
          "비교하다가 만나는 문제예요. 속도가 이상하면 생각 글과 첫 호출부터 봐요. 답이 몇 분이 지나도 안 끝나면 Ctrl+C로 멈추고 num_predict로 상한을 정해요.", fs=26, rowh=104)
d.recap([("받기 전에 후보를 뺄 때", "네 가지", "종류, 라이선스, 메모리, 한국어", GRAY), ("모델 하나를 잴 때", "compare.py", "uv run compare.py qwen3.5:2b", B), ("틀린 문의를 볼 때", "diff.py", "uv run diff.py 결과1.json 결과2.json", C_), ("메모리를 볼 때", "ollama ps", "파일 크기로 짐작하지 않기", A),
         ("차이가 우연인지 볼 때", "coin.py", "한쪽만 맞힌 수를 동전과 견주기", ERR), ("고른 이유를 남길 때", "choice.md", "고른 것, 버린 것, 다시 볼 날", OK)],
        "휴대폰과 브라우저 안에 든 모델을 확인하고, 없으면 우리 서버가 대신 답하게 해요.",
        "오늘 쓴 것을 모았어요. 후보를 네 가지로 줄이고, 같은 조건으로 재고, 틀린 문의를 읽고, 차이가 우연인지 보고, 카드로 남겨요. 다음 강의에서는 우리가 고를 수 없는 모델을 만나요. 손님의 휴대폰과 브라우저에 이미 든 모델이에요.")
d.cheatsheet("모델 비교하고 고르기", ("같게 둘 것", B, [("문의", "정답을 붙인 같은 평가셋"), ("부탁 글", "모델마다 바꾸지 않기"), ("format", "답의 모양도 같게"), ("num_ctx", "메모리와 속도가 달라져요"), ("think", "한쪽만 켜지 않기"), ("첫 호출", "불러오기 시간으로 따로 적기")]),
             ("읽고 적을 것", A, [("맞힌 수", "쉬운 문의와 헷갈리는 문의를 나눠서"), ("틀린 문의", "한 분류를 통째로 못 고르는지"), ("한쪽만 맞힌 수", "6 대 2 정도는 우연일 수 있어요"), ("속도", "여러 번 재고 범위로"), ("메모리", "켜 둔 채 ollama ps"), ("선택 기록", "버린 이유와 다시 볼 날까지")]),
             "한 장 요약이에요. 왼쪽은 잴 때 같게 둘 것, 오른쪽은 결과에서 읽고 적을 것이에요.", kw=(200, 260))

ORDER = ["cover", "toc", "gap", "big", "board", "filter", "three", "same", "ask", "measure", "run", "tab", "mem", "diff", "coin", "think", "noise", "leak", "card", "jobs", "trouble", "recap", "cheatsheet"]
print(d.finish(ORDER, [("Lightbulb", A, "들어가기", "gap", "big"), ("Search", GRAY, "후보 줄이기", "board", "three"), ("Tool", B, "같은 조건으로 재기", "same", "run"), ("Activity", OK, "결과 읽기", "tab", "coin"), ("Warning", ERR, "불공평한 비교", "think", "leak"), ("Settings", OR, "고르고 적기", "card", "jobs")],
               "순서예요. 같은 문의에서 세 모델이 얼마나 다른지 보고, 후보를 줄여요. 같은 조건으로 재고, 표와 틀린 문의를 읽어요. 비교를 망치는 것 세 가지를 보고, 마지막에 하나를 골라 기록해요."))
