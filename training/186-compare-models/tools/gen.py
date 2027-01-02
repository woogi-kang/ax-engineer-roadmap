"""Generates every slide of "모델 비교하고 고르기" (로컬 모델 골라 쓰기 3강) and slides/deck.json.

Story: three models could sort an online shop's questions. A leaderboard cannot say which, so we measure. Part 1 shows the gap
on our own 40 questions. Part 2 cuts candidates without running anything. Part 3 measures them under one set of
conditions. Part 4 reads the table: file size is not memory, where each one fails, and whether 6 against 2 could be luck.
Part 5 is what makes a comparison unfair. Part 6 picks one and writes the choice down. The recorded numbers are mentioned once, in the notes of slide 3.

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
d.cover(["모델 비교하고", "고르기"], ["같은 문의 40개로 세 모델을 재고", "하나를 골라 이유를 남겨요"], art,
        "오늘은 후보 모델 셋에 똑같은 문의 40개를 보내서 하나를 골라요. 공개된 순위표 대신 우리 문의에서 몇 개를 맞히는지, 얼마나 빠른지, 메모리를 얼마나 쓰는지 직접 재요. 그다음 점수 차이가 우연으로도 나올 만한지 확인하고, 고른 이유를 파일로 남겨요. 정답을 붙인 평가셋으로 채점하는 방법은 LLM API와 프롬프팅 6강에서 배운 그대로예요.")

# ===== part 1
P = ["점수가 갈린 세 모델", "후보 줄이기", "같은 조건으로 재기", "결과 읽기", "잘못된 비교", "고르고 기록하기"]
E = [f"{k + 1}. {t}" for k, t in enumerate(P)]
o = d.page("gap", E[0], "새 버전인 qwen3.5가 문의를 더 많이 틀렸어요")
o += bars(240, list(zip(NAMES, RIGHT, COLS)), 40, "개")
o.append(caption(740, "문의 40개를 배송, 교환, 결제, 기타로 나눴을 때 맞힌 수예요.", 4))
o.append(caption(794, "모델 이름과 크기만 봐서는 이 차이를 알 수 없어요.", 4, color=GRAY, size=26))
d.save("gap", o, "원두, 컵, 옷을 함께 파는 쇼핑몰에서 고객 문의를 qwen3 4b로 나누고 있다고 해 볼게요. 팀원이 qwen3.5가 새로 나왔으니 바꾸자고 했어요. 바꾸기 전에 같은 문의 40개를 보내 봤더니, 쓰던 모델은 33개를 맞혔고 qwen3.5는 2b가 29개, 0.8b가 22개였어요. 모델 크기가 서로 달라서 버전끼리 비교한 결과는 아니에요. 그래도 새로 나온 모델이 우리 일에서 늘 더 낫지는 않다는 것은 알 수 있어요. 오늘 나오는 시간과 메모리는 2026년 12월 23일에 M1 Max Mac의 Ollama 0.40.25로 잰 값이라 여러분 컴퓨터에서는 달라요.", part=("p1", P[0]))

o = d.page("big", E[0], "모델은 네 단계로 골라요")
for k, (n, s_, c) in enumerate((("1 줄이기", "쓸 수 없는 모델을 빼요", GRAY), ("2 재기", "같은 문의를 보내요", B), ("3 읽기", "표와 틀린 문의를 봐요", A), ("4 기록하기", "고른 이유를 남겨요", OK))):
    o.append(nbox(96 + k * 444, 340, 396, 200, n, c, s_, order=k + 1, fs=44, mono=False))
    if k:
        o.append(arrow(96 + k * 444 - 44, 440, 96 + k * 444 - 6, 440, GRAY, k + 1, 6, 16))
o.append(caption(640, "1단계는 내려받기 전에 끝내고, 두세 개만 받아서 재요.", 5))
d.save("big", o, "먼저 실행해 보지 않아도 뺄 수 있는 모델부터 빼요. 남은 두세 개만 내려받아 같은 문의로 재고, 맞힌 수와 함께 어떤 문의를 틀렸는지 읽어요. 마지막에는 고른 이유를 적어요. 석 달 뒤에 새 모델이 나오면 이 기록을 꺼내서 같은 방법으로 다시 재면 돼요.")

# ===== part 2
o = d.page("board", E[1], "순위표 점수는 우리 문의로 잰 점수가 아니에요")
R = [["언어", "영어 중심, 한국어는 따로", "한국어로 쓴 고객 문의"], ["모델 파일", "양자화하지 않은 원본이 많아요", "양자화해서 내려받은 파일"], ["문제", "수학, 코드, 지식", "문의를 네 가지로 나누기"], ["실행하는 곳", "인터넷에 있는 서버", "내 컴퓨터"]]
o.append(table(96, 210, 1728, [("", 300), ("순위표", 740), ("우리가 쓸 때", 688)], R, fs=36, rowh=122, colors={(k, 2): A for k in range(4)}, attrs=STAGGER(1, 110)))
o.append(caption(870, "순위표에서는 후보만 찾고, 모델은 우리 문의로 직접 재서 골라요.", 2))
d.save("board", o, "순위표는 후보를 찾을 때 도움이 돼요. 다만 순위표에서 푸는 문제는 우리 일과 달라요. Artificial Analysis의 지수를 예로 들면 영어 문제가 중심이고 한국어 점수는 따로 보여 줘요. 점수를 잰 모델은 양자화하지 않은 원본일 때가 많은데, 우리는 크기를 줄인 파일을 받아요. 문제도 수학이나 코드가 많아요. 그래서 고객 문의를 얼마나 잘 나누는지는 직접 재야 알 수 있어요.", part=("p2", P[1]))

o = d.page("filter", E[1], "내려받기 전에 확인할 네 가지")
R = [["종류", "글을 받아 글로 답하나요", "임베딩 모델"], ["라이선스", "회사 업무에 써도 되나요", "EXAONE 4.5 (상업 이용 금지)"], ["메모리", "내 컴퓨터에서 실행되나요", "gpt-oss:20b (파일만 14GB)"], ["언어", "한국어를 지원하나요", "지원 언어에 한국어가 없는 모델"]]
o.append(table(96, 210, 1728, [("확인할 것", 300), ("질문", 640), ("제외되는 예", 788)], R, fs=36, rowh=122, colors={(k, 2): ERR for k in range(4)}, attrs=STAGGER(1, 110)))
o.append(caption(870, "하나라도 맞지 않으면 제외해요. 이번에는 모델에 메모리를 8GB까지만 써요.", 2))
d.save("filter", o, "점수가 아무리 높아도 쓸 수 없는 모델이 있어요. 임베딩 모델은 글을 숫자로 바꾸는 모델이라 분류 이름을 답하지 못해요. EXAONE 4.5는 라이선스가 상업 이용을 금지해서 쇼핑몰 업무에 쓸 수 없어요. 라이선스 읽는 법은 로컬 LLM 시작하기 2강에서 배웠어요. 메모리는 노트북에서 모델에 8GB까지만 쓰기로 정했으니 파일만 14GB인 모델은 빼요. 네 가지 모두 모델 페이지를 읽으면 확인할 수 있어요.")

o = d.page("three", E[1], "남은 후보 셋: 2b 파일이 4b보다 커요")
R = [["qwen3:4b-instruct-2507-q4_K_M", "4.0B", "Q4_K_M", "2.5GB"], ["qwen3.5:2b", "2.2B", "mxfp8", "3.1GB"], ["qwen3.5:0.8b", "0.85B", "mxfp8", "1.2GB"]]
o.append(table(96, 220, 1728, [("이름", 760), ("파라미터 수", 300), ("양자화", 334), ("내려받는 크기", 334)], R, fs=36, rowh=130, colors={(0, 0): A, (1, 0): B, (2, 0): C_, (1, 3): ERR}, mono_cols=(0, 2), attrs=STAGGER(1, 120)))
o.append(caption(800, "4b는 숫자 하나를 4비트쯤, 2b는 8비트쯤으로 저장했어요.", 2))
o.append(caption(854, "셋 다 Apache 2.0이에요. 컴퓨터에 따라 양자화가 다른 파일을 받을 수 있어요.", 2, color=GRAY, size=26))
d.save("three", o, "후보는 셋이에요. 지금까지 쓰던 qwen3 4b, 1강에서 받은 qwen3.5 2b, 그리고 가장 작은 0.8b예요. 셋 다 Apache 2.0이라 회사 업무에 쓸 수 있고, 라이선스는 ollama show에서 확인했어요. 표에서 2b의 파일 크기를 보세요. 파라미터 수는 4b의 절반쯤인데 파일은 더 커요. 숫자 하나하나를 덜 줄여서 저장했기 때문이에요. 이름에 붙은 b만 보고 가벼운 모델이라고 판단하면 틀릴 수 있어요.")

# ===== part 3
o = d.page("same", E[2], "모델 이름만 바꾸고 나머지는 모두 같게 둬요")
R = [["문의와 정답", "cases.json 40개"], ["프롬프트", "RULES 하나"], ["답의 형식", "format, 네 분류"], ["옵션", "temperature 0, num_ctx 4096, 추론 과정 끔"], ["컴퓨터", "한 번에 모델 하나만 실행"]]
o.append(table(96, 210, 1080, [("같게 두는 것", 370), ("이번에 쓴 값", 710)], R, fs=34, rowh=112, attrs=STAGGER(1, 90)))
o.append(nbox(1264, 300, 560, 200, "model=", B, "바꾸는 값은 이것 하나", order=2, fs=52))
o.append(put(1264, 540, 560, "두 가지를 함께 바꾸면 무엇 때문에 점수가 달라졌는지 알 수 없어요.", 32, INK, 700, 3))
d.save("same", o, "모델마다 프롬프트를 다르게 쓰면 점수가 올랐을 때 모델 덕분인지 프롬프트 덕분인지 알 수 없어요. 그래서 바꾸는 값은 모델 이름 하나로 정해요. 문의 40개는 쉬운 것 20개와 헷갈리는 것 20개이고, 프롬프트와 답의 형식, 옵션도 모두 같아요. 모델이 답하기 전에 추론 과정을 적는 기능은 세 모델 모두 꺼 둬요. 그리고 모델은 한 번에 하나만 실행해요. 두 개가 함께 올라가 있으면 메모리와 GPU를 나눠 써서 속도가 달라져요.", part=("p3", P[2]))

o = d.page("ask", E[2], "문의 하나를 보내고 걸린 시간을 재요")
c = Code(96, 196, 1728, src("compare.py", "    start = time.perf_counter()\n    response", "    try:"), title="compare.py · ask()", fs=29, sid="ask", path="~/llm-shop")
o += [c.html(), c.mark(1, c.find("model=model"), "model=model", B), c.tag(1, c.find("model=model"), "바꾸는 값", B), c.box(2, c.find("format=SHAPE"), "format=SHAPE", A), c.under(2, c.find("think=False"), "think=False", A), c.mark(3, c.find("seconds ="), "seconds", OK), c.mark(4, c.find("speed ="), "response.eval_count / (response.eval_duration", C_)]
o.append(caption(196 + c.h + 40, "eval_count는 만든 토큰 수, eval_duration은 걸린 시간(10억분의 1초)이에요.", 5))
d.save("ask", o, "compare.py에서 문의 하나를 보내는 부분이에요. ollama.chat을 호출하기 전과 후의 시각을 빼서 걸린 초를 구해요. 초당 토큰은 Ollama가 답과 함께 보내는 값으로 계산해요. eval_count는 만든 토큰 수, eval_duration은 만드는 데 걸린 시간이에요. 단위가 10억분의 1초라서 10억으로 나눠 초로 바꿔요. 로컬 LLM 시작하기 3강에서 --verbose로 본 eval rate와 같은 값이에요.")

o = d.page("measure", E[2], "첫 호출은 따로 재고 나머지는 중앙값을 써요")
c = Code(96, 196, 1728, src("compare.py", "    start = time.perf_counter()\n    ask(model", "    return {\n        \"model\""), title="compare.py · measure()", fs=30, sid="measure", path="~/llm-shop")
o += [c.html(), c.mark(1, c.find('ask(model, "안녕'), 'ask(model, "안녕하세요")', C_), c.tag(1, c.find('ask(model, "안녕'), "모델을 메모리에 올리는 호출", C_), c.mark(2, c.find("rows ="), "for case in cases", B), c.under(3, c.find("memory ="), "ollama.ps()", A)]
y = 196 + c.h + 46
for k, (n, s_, c2) in enumerate((("불러오기", "2.3초", C_), ("문의 1", "0.3초", B), ("문의 2", "0.3초", B), ("문의 3", "0.3초", B))):
    o.append(nbox([96, 800, 1144, 1488][k], y, [680, 320, 320, 336][k], 130, n, c2, s_, order=4, fs=32, mono=False))
o.append(caption(y + 176, "첫 호출까지 넣어 평균을 내면 모든 문의가 실제보다 느려 보여요.", 5))
d.save("measure", o, "모델을 처음 호출하면 파일을 메모리에 올리느라 오래 걸려요. 그래서 안녕하세요라고 먼저 보내서 이 시간을 따로 재고, 그다음 문의 40개를 재요. 걸린 시간은 중앙값으로 정리해요. 중앙값은 크기순으로 늘어놓았을 때 가운데에 있는 값이라, 컴퓨터가 잠깐 바빠서 문의 하나가 유난히 오래 걸려도 크게 달라지지 않아요. 메모리는 ollama.ps로 읽어요. 터미널에서 ollama ps를 실행했을 때와 같은 값이에요. 아래 그림의 2.3초는 4b를 세 번 쟀을 때 가장 오래 걸린 값이에요.")

o = d.page("run", E[2], "세 모델의 측정 결과")
rows = []
for k, (n, r) in enumerate(zip(("qwen3:4b-instruct-2507-q4_K_M", "qwen3.5:2b", "qwen3.5:0.8b"), ("01", "02", "03"))):
    body = O(f"186-{r}").split("\n")[1].strip().split("  ")
    rows += [("cmd", f"uv run compare.py {n}"), ("out", "  " + "  ".join(body[:3])), ("out", "  " + "  ".join(body[3:]))]
t = term("run", rows, fs=33)
o += [t.html()] + [t.mark(k + 1, 1 + k * 3, f"{RIGHT[k]}/40", COLS[k]) for k in range(3)]
o.append(caption(200 + t.h + 40, "format으로 답의 형식을 정해서 형식 오류는 셋 다 0개예요.", 4))
d.save("run", o, "모델 하나를 재는 데 30초가 걸리지 않았어요. 한 모델을 재고 나면 ollama stop으로 메모리에서 내리고 다음 모델을 재요. 맞힌 문의 옆에는 형식 오류, 시간, 메모리가 나와요. 형식 오류가 셋 다 0개인 것은 format에 분류 이름 네 개를 적어서 다른 답이 나올 수 없었기 때문이에요. 결과는 result로 시작하는 JSON 파일에 저장되고, 다음 장의 표는 이 파일로 만들어요.")

# ===== part 4
o = d.page("tab", E[3], "가장 정확한 모델과 가장 빠른 모델이 달라요")
R = [["맞힌 문의"] + [f"{v}/40" for v in RIGHT], ["쉬운 문의 20개"] + [str(v) for v in EASY], ["헷갈리는 문의 20개"] + [str(v) for v in HARD], ["문의 하나"] + [f"{r['seconds']:.2f}초" for r in RES], ["초당 토큰"] + [str(r["speed"]) for r in RES], ["메모리"] + [f"{r['memory']}GB" for r in RES]]
o.append(table(96, 200, 1728, [("", 480), (NAMES[0], 416), (NAMES[1], 416), (NAMES[2], 416)], R, fs=36, rowh=102, colors={(0, 1): OK, (2, 1): OK, (3, 3): OK, (4, 3): OK, (5, 3): OK, (0, 3): ERR, (5, 2): ERR}, attrs=STAGGER(1, 100)))
o.append(caption(950, "4b와 2b의 점수 차이는 모두 헷갈리는 문의에서 나왔어요.", 2))
d.save("tab", o, "가장 많이 맞힌 모델은 4b이고 가장 빠른 모델은 0.8b예요. 쉬운 문의 줄을 보면 4b와 2b가 똑같이 19개예요. 쉬운 문의만 모아서 쟀다면 두 모델이 같다고 잘못 판단했을 거예요. 속도는 셋 다 1초가 안 걸려요. 상담원이 문의를 하나씩 확인하는 일이라면 0.1초와 0.3초의 차이는 크지 않아요. 그래서 이 일에서는 맞힌 수를 먼저 봐요.", part=("p4", P[3]))

o = d.page("mem", E[3], "파일이 작아도 메모리는 비슷하게 쓸 수 있어요")
o.append(put(470, 206, 700, "연한 막대는 파일 크기, 진한 막대는 메모리", 26, GRAY))
for k, (n, f_, m_, c) in enumerate(zip(NAMES, (2.5, 3.1, 1.2), [r["memory"] for r in RES], COLS)):
    yy = 270 + k * 190
    o.append(put(96, yy + 30, 360, n, 34, c, 700, k + 1))
    for j, (v, op) in enumerate(((f_, .35), (m_, 1))):
        o.append(f'<div{rise(k + 1)} style="position:absolute;left:470px;top:{yy + j * 64}px;width:{int(v * 200)}px;height:52px;background:{c};opacity:{op};border-radius:8px"></div>')
        o.append(put(470 + int(v * 200) + 20, yy + j * 64 - 2, 220, f"{v}GB", 34, c if j else GRAY, 800, k + 1))
o.append(caption(860, "0.8b는 파일이 1.2GB인데 메모리를 3.0GB 써요. ollama ps로 직접 확인해요.", 4))
d.save("mem", o, "0.8b는 내려받는 크기가 1.2GB로 4b의 절반도 안 돼요. 그런데 실행하면 3.0GB를 써서 4b의 3.2GB와 비슷해요. 2b는 4.9GB로 가장 많이 쓰고, 세 번 쟀을 때 4.7에서 4.9GB 사이였어요. 로컬 LLM 시작하기 3강에서 메모리를 계산한 식은 qwen3 4b의 구조에 맞춘 것이라 다른 모델에는 그대로 쓸 수 없어요. 모델을 실행해 둔 채 ollama ps로 확인하는 것이 정확해요.")

o = d.page("diff", E[3], "0.8b는 기타를 한 번도 고르지 않았어요")
pick = [l for l in O("186-06").split("\n") if "영업시간" in l or "주차" in l or "디카페인" in l or "배송비가" in l]
t = term("diff", [("cmd", "uv run diff.py result-qwen3-4b-instruct-2507-q4_K_M.json result-qwen3.5-0.8b.json")] + [("out", l) for l in pick] + [("dim", "… (9줄 생략)"), ("ok", O("186-06").split("\n")[-1])], fs=31)
o += [t.html()] + [t.mark(1, 1 + k, "/ " + l.split(" / ")[1].split(" · ")[0], ERR) for k, l in enumerate(pick)]
y = 200 + t.h + 40
R = [["정답이 기타인 문의", "10개", "8개", "6개", "0개"]]
o.append(table(96, y, 1728, [("", 520), ("문의 수", 280), (NAMES[0], 310), (NAMES[1], 310), (NAMES[2], 308)], R, fs=36, rowh=100, colors={(0, 4): ERR, (0, 2): OK}, attrs=STAGGER(2)))
o.append(caption(y + 240, "맞힌 수 22개만 봤다면 기타를 모두 틀린 것을 몰랐을 거예요.", 3))
d.save("diff", o, "diff.py는 두 모델의 답이 다른 문의만 보여 줘요. 빗금 앞이 4b, 뒤가 0.8b의 답이에요. 영업시간을 물었는데 0.8b는 배송이라고 답했어요. 정답이 기타인 문의 10개를 모두 틀렸고, 40개 가운데 기타라고 답한 적이 한 번도 없어요. 실제로 쓰면 기타 문의가 모두 배송, 교환, 결제 담당자에게 가고, 담당자가 하나씩 다시 나눠야 해요. 틀린 문의를 읽어야 이런 문제를 찾을 수 있어요.")
etc = [sum(h and c["answer"] == "기타" for h, c in zip(hh, cases)) for hh in hits]
assert etc == [8, 6, 0], etc

o = d.page("coin", E[3], "점수 차이가 우연히 나올 비율을 계산해요")
L = [l.split(": ") for l in O("186-11").split("\n")]
o.append(put(96, 206, 1700, "두 모델의 답이 갈린 문의에서 한쪽만 맞힌 수를 비교해요", 32, SUB))
R = [["4b와 2b", "6 대 2", "8번 던져 한쪽이 6번 이상", L[0][1]], ["2b와 0.8b", "9 대 2", "11번 던져 한쪽이 9번 이상", L[1][1]], ["4b와 0.8b", "12 대 1", "13번 던져 한쪽이 12번 이상", L[2][1]]]
o.append(table(96, 270, 1728, [("비교한 모델", 360), ("한쪽만 맞힌 문의", 340), ("동전 던지기로 바꾸면", 640), ("우연히 나올 비율", 388)], R, fs=36, rowh=124, colors={(0, 3): ERR, (1, 3): OR, (2, 3): OK}, attrs=STAGGER(1, 130)))
o.append(caption(820, "6 대 2는 우연일 수 있어서 문의를 더 모아요. 12 대 1이면 4b가 더 정확하다고 봐요.", 2))
o.append(why("정확도가 같은 두 모델도 문의 몇 개는 우연히 다르게 맞혀서, 차이를 판단할 기준이 필요해요", 3))
d.save("coin", o, "4b는 33개, 2b는 29개를 맞혔어요. 이 차이가 우연인지 계산해 볼게요. 두 모델이 함께 맞히거나 함께 틀린 문의로는 어느 쪽이 나은지 알 수 없어서, 한쪽만 맞힌 문의의 수를 비교해요. 4b만 맞힌 문의가 6개, 2b만 맞힌 문의가 2개예요. 정확도가 같다면 이 8개를 어느 쪽이 맞힐지는 동전 던지기와 같아요. 동전을 8번 던졌을 때 한쪽이 6번 이상 나오는 일은 열 번에 세 번쯤 있어요. 그래서 아직 4b가 2b보다 정확하다고 말할 수 없어요. 12 대 1은 천 번에 네 번쯤이라 우연으로 보기 어려워요. 이 비율은 coin.py에서 동전 던지기를 10만 번 되풀이해서 구했어요.")
assert L[0][1] == "28.6%" and L[2][1] == "0.4%"

# ===== part 5
o = d.page("think", E[4], "추론 과정을 켜면 같은 모델이 50배 넘게 느려져요")
T7 = O("186-07").split("\n")
t = term("think", [("cmd", "uv run fair.py qwen3.5:2b"), ("ok", T7[0]), ("err", T7[1])], fs=40, lh=1.9)
s0, s1 = [float(l.split("문의 하나 ")[1].split("초")[0]) for l in T7]
o += [t.html(), t.mark(1, 1, f"{s0:.2f}초", OK), t.mark(2, 2, f"{s1:.2f}초", ERR), t.under(3, 2, "648토큰", ERR)]
y = 200 + t.h + 50
o.append(table(96, y, 1728, [("", 640), ("추론 과정 끔", 544), ("추론 과정 켬", 544)], [["qwen3.5 2b", f"{s0:.2f}초", f"{s1:.2f}초"], ["qwen3 4b instruct", "0.44초", "0.43초"]], fs=36, rowh=104, colors={(0, 2): ERR}, attrs=STAGGER(4)))
o.append(caption(y + 350, "4b는 추론 과정을 적지 않아요. 기본값 그대로 재면 두 모델의 조건이 달라져요.", 5))
d.save("think", o, "qwen3.5는 답하기 전에 추론 과정을 적는 기능이 기본으로 켜져 있어요. 터미널의 두 줄은 이 기능을 끈 결과와 켠 결과예요. 켠 채로 재면 문의 하나에 9초가 넘게 걸려요. 답은 분류 이름 하나인데 그 앞에 추론 과정을 600토큰 넘게 적기 때문이에요. qwen3 4b instruct는 추론 과정을 적지 않는 모델이라 켜도 시간이 그대로예요. 그래서 비교할 때는 모든 모델에 think=False를 넘겨요. 처음에 토큰 상한 없이 켰을 때는 문의 하나가 8분이 넘도록 끝나지 않아서 멈췄고, 그 뒤로는 num_predict로 1,000토큰까지만 쓰게 정했어요. 추론 과정을 켜면 더 많이 맞히는지는 재지 않았어요.", part=("p5", P[4]))
assert 50 < s1 / s0 < 65, s1 / s0
assert O("186-08").split("\n")[0].split("하나 ")[1].startswith("0.44초") and "0.43초" in O("186-08")

o = d.page("noise", E[4], "세 번 쟀더니 맞힌 수는 같고 속도는 달랐어요")
R = [["qwen3 4b", "33, 33, 33", "0.32, 0.33, 0.32초", "1.2, 2.3, 1.8초"], ["qwen3.5 2b", "29, 29, 29", "0.20, 0.24, 0.17초", "1.0, 3.3, 0.9초"], ["qwen3.5 0.8b", "22, 22, 22", "0.10, 0.12, 0.11초", "4.5, 1.5, 0.6초"]]
for k, r in enumerate(RES):  # the first of the three numbers is the run saved in src
    assert R[k][2].startswith(f"{r['seconds']:.2f}") and R[k][3].startswith(str(r["load"]))
o.append(table(96, 220, 1728, [("", 360), ("맞힌 문의", 400), ("문의 하나", 520), ("불러오기", 448)], R, fs=36, rowh=128, colors={(k, 0): COLS[k] for k in range(3)} | {(k, 3): ERR for k in range(3)}, attrs=STAGGER(1, 120)))
o.append(caption(800, "0.8b를 불러오는 시간은 0.6초에서 4.5초까지 달랐어요. 속도는 범위로 적어요.", 2))
o.append(caption(854, "재는 동안 컴퓨터에서 다른 프로그램도 실행되고 있었어요.", 2, color=GRAY, size=26))
d.save("noise", o, "같은 측정을 세 번 했어요. temperature를 0으로 두고 조건을 모두 같게 했더니 맞힌 수는 세 번 다 같았지만 속도는 매번 달랐어요. 0.8b를 불러오는 시간은 4.5초였다가 0.6초가 됐어요. 파일을 디스크에서 새로 읽었는지, 방금 읽은 내용이 메모리에 남아 있었는지, 다른 프로그램이 바빴는지에 따라 달라져요. 그러니 한 번 잰 값으로 0.1초 차이를 비교하지 말고, 실제로 쓸 컴퓨터에서 여러 번 재서 범위로 적어요.")

o = d.page("leak", E[4], "프롬프트를 고칠 때 본 문의로 채점하지 않아요")
o.append(nbox(96, 230, 520, 170, "고칠 때 보는 문의 20개", B, "틀린 문의를 보고 프롬프트를 고쳐요", order=1, fs=38, mono=False))
o.append(arrow(632, 315, 684, 315, GRAY, 1, 6, 16))
o.append(nbox(700, 230, 520, 170, "프롬프트 정하기", GRAY, "세 모델에 똑같이 써요", order=2, fs=38, mono=False))
o.append(arrow(1236, 315, 1288, 315, GRAY, 2, 6, 16))
o.append(nbox(1304, 230, 520, 170, "채점하는 문의 20개", OK, "고칠 때 보지 않은 문의", order=3, fs=38, mono=False))
R = [["한 모델이 틀린 문의만 보고 고쳐요", "그 모델에 유리한 프롬프트가 돼요"], ["고칠 때 본 문의로 다시 채점해요", "점수가 실제보다 높게 나와요"]]
o.append(table(96, 480, 1728, [("이렇게 하면", 864), ("생기는 일", 864)], R, fs=36, rowh=112, colors={(k, 1): ERR for k in range(2)}, attrs=STAGGER(4, 110)))
o.append(caption(880, "이번에는 프롬프트를 고치지 않아서 40개를 모두 채점에 썼어요.", 5))
d.save("leak", o, "점수가 낮으면 프롬프트를 고쳐도 괜찮아요. 다만 고칠 때 본 문의로 다시 채점하면 점수가 실제보다 높게 나와요. 그 문의에 맞춰 고쳤으니까요. 2강에서 확률 기준을 정할 때 고르는 문의와 채점하는 문의를 나눈 것과 같은 이유예요. 또 한 모델이 틀린 문의만 보고 고치면 그 모델에 유리해져요. 고친 프롬프트는 세 모델에 똑같이 넣고 다시 재요.")

# ===== part 6
o = d.page("card", E[5], "고른 이유와 고르지 않은 이유를 함께 적어요")
R = [["할 일", "문의를 배송, 교환, 결제, 기타로 나누기"], ["고른 모델", "qwen3:4b-instruct-2507-q4_K_M"], ["잰 값", "33/40, 문의 하나에 0.32초, 메모리 3.2GB"], ["고르지 않은 이유", "2b는 29개만 맞힘, 0.8b는 기타를 한 번도 안 고름"], ["남은 문제", "헷갈리는 20개 중 6개를 틀려서 상담원이 확인"], ["다시 비교할 때", "2027-03-23, 또는 문의 종류가 늘어날 때"]]
o.append(table(96, 200, 1728, [("choice.md", 360), ("2026-12-23 · Ollama 0.40.25 · M1 Max", 1368)], R, fs=34, rowh=104, colors={(1, 1): A, (3, 1): ERR, (5, 1): OR}, attrs=STAGGER(1, 100)))
o.append(caption(960, "회사에서는 ollama ls의 모델 ID와 프롬프트 버전도 함께 적어요.", 2))
d.save("card", o, "우리는 qwen3 4b를 골랐어요. 가장 많이 맞혔고 메모리도 2b보다 적게 써요. 2b와의 차이는 우연일 수도 있지만, 덜 맞히면서 메모리를 더 쓰는 모델로 바꿀 이유는 없어요. 몇 달 뒤에 누가 왜 이 모델을 쓰냐고 물으면 이 파일을 보여 주면 돼요. 회사에서는 모델 ID도 같이 적어요. 이름이 같아도 다시 내려받으면 다른 파일일 수 있고, 그때는 ID가 달라져요. 프롬프트나 모델을 바꾸는 PR마다 자동으로 평가하는 방법은 LLM 운영 3강에서 배워요.", part=("p6", P[5]))

o = d.page("jobs", E[5], "하는 일이 바뀌면 모델도 다시 골라요")
R = [["문의 분류", "정확도", "qwen3 4b", "세 후보 중 가장 많이 맞혔어요"], ["영수증 사진 읽기", "사진 입력", "qwen3.5 2b", "4b는 사진을 받지 못해요"], ["애매한 문의 넘기기", "확률", "d3 2b", "같은 문의에서 4b처럼 33개를 맞혔어요"], ["입력 중에 제안하기", "속도", "다시 재요", "0.8b도 후보예요. 새 평가셋으로 재요"]]
o.append(table(96, 210, 1728, [("할 일", 420), ("먼저 볼 것", 340), ("고른 모델", 300), ("이유", 668)], R, fs=33, rowh=126, colors={(0, 2): A, (1, 2): B, (2, 2): MAG, (3, 2): OR}, attrs=STAGGER(1, 110)))
o.append(caption(880, "일마다 평가셋과 선택 기록을 따로 만들어요.", 2))
d.save("jobs", o, "문의 분류에는 4b를 골랐지만 영수증 사진에는 쓸 수 없어요. 4b는 사진을 받지 못해서 1강에서 쓴 2b로 읽어요. 애매한 문의를 상담원에게 넘기려면 확률이 필요하니 2강의 decision 모델을 써요. 2강에서 같은 문의 40개로 쟀을 때 4b와 똑같이 33개를 맞혔어요. 고객이 글을 쓰는 동안 바로 제안을 보여 주는 일이라면 속도가 중요하니 0.8b도 후보가 돼요. 대신 그 일에 맞는 문제를 새로 만들어서 재야 해요.")

d.trouble([["순위표 1등인데 우리 문의를 많이 틀려요", "순위표는 다른 문제로 잰 점수예요", "우리 평가셋으로 재요"], ["잴 때마다 속도가 달라요", "다른 프로그램이 함께 실행돼요", "여러 번 재고 범위로 적어요"], ["한 모델만 수십 배 느려요", "그 모델만 추론 과정이 켜져 있어요", "모든 모델에 think=False"], ["첫 문의만 오래 걸려요", "모델을 메모리에 올리는 시간이에요", "첫 호출을 따로 재요"],
           ["model '…' not found", "모델을 내려받지 않았어요", "ollama pull 이름"], ["답이 몇 분째 끝나지 않아요", "만들 토큰의 상한이 없어요", "num_predict를 정해요"]],
          "비교하다가 만나는 문제를 증상으로 찾는 표예요. 속도가 이상하면 추론 과정이 켜져 있는지, 첫 호출이 섞였는지부터 확인해요. 몇 분이 지나도 답이 끝나지 않으면 Ctrl+C로 멈추고 num_predict로 상한을 정해요.", fs=26, rowh=104)
d.recap([("내려받기 전에 후보를 줄일 때", "네 가지 확인", "종류, 라이선스, 메모리, 한국어", GRAY), ("모델 하나를 잴 때", "compare.py", "uv run compare.py qwen3.5:2b", B), ("틀린 문의를 읽을 때", "diff.py", "uv run diff.py 결과1.json 결과2.json", C_), ("메모리를 확인할 때", "ollama ps", "모델을 실행해 둔 채 보기", A),
         ("차이가 우연인지 볼 때", "coin.py", "한쪽만 맞힌 문의 수로 계산하기", ERR), ("고른 이유를 남길 때", "choice.md", "고른 이유, 고르지 않은 이유, 날짜", OK)],
        "휴대폰과 브라우저에 들어 있는 모델을 확인하고, 없으면 우리 서버가 대신 답하게 해요.",
        "오늘 쓴 도구를 언제 쓰는지로 정리했어요. 후보를 줄이고, 같은 조건으로 재고, 틀린 문의를 읽고, 차이가 우연인지 계산한 다음 기록을 남겨요. 다음 강의에서는 우리가 고를 수 없는 모델을 다뤄요. 고객의 휴대폰과 브라우저에 이미 들어 있는 모델이에요.")
d.cheatsheet("모델 비교하고 고르기", ("같게 두는 것", B, [("문의", "정답을 붙인 같은 평가셋"), ("프롬프트", "모델마다 바꾸지 않기"), ("format", "답의 형식도 같게"), ("num_ctx", "값이 다르면 메모리와 속도가 달라져요"), ("think", "모든 모델에서 끄거나 모두 켜기"), ("첫 호출", "불러오는 시간으로 따로 적기")]),
             ("읽고 기록할 것", A, [("맞힌 수", "쉬운 문의와 헷갈리는 문의를 나눠서"), ("틀린 문의", "한 번도 고르지 않은 분류가 있는지"), ("한쪽만 맞힌 수", "6 대 2 정도는 우연일 수 있어요"), ("속도", "여러 번 재고 범위로"), ("메모리", "모델을 실행해 둔 채 ollama ps"), ("선택 기록", "고르지 않은 이유와 다시 비교할 날짜")]),
             "한 장 요약이에요. 왼쪽은 모델을 잴 때 같게 두는 값이고, 오른쪽은 결과에서 읽고 기록할 것이에요. 새 모델이 나와서 다시 비교할 때 이 장을 먼저 보면 돼요.", kw=(200, 260))

ORDER = ["cover", "toc", "gap", "big", "board", "filter", "three", "same", "ask", "measure", "run", "tab", "mem", "diff", "coin", "think", "noise", "leak", "card", "jobs", "trouble", "recap", "cheatsheet"]
print(d.finish(ORDER, [("Lightbulb", A, P[0], "gap", "big"), ("Search", GRAY, P[1], "board", "three"), ("Tool", B, P[2], "same", "run"), ("Activity", OK, P[3], "tab", "coin"), ("Warning", ERR, P[4], "think", "leak"), ("Settings", OR, P[5], "card", "jobs")],
               "먼저 같은 문의에서 세 모델의 점수가 얼마나 다른지 보고, 내려받기 전에 후보를 줄여요. 그다음 같은 조건으로 재서 표와 틀린 문의를 읽어요. 비교를 잘못하게 되는 경우 세 가지를 확인하고, 마지막에 모델 하나를 골라 기록해요."))
