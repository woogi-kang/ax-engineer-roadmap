"""이 강의의 실습 칸이에요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델은 부르지 않아요. src/result-*.json에 담긴 세 모델의 실제 답과 정답을 숨은 칸에 넣고, 수강생은 채점과 비교를 고쳐요.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

SRC = HERE.parent / "src"
P3, P4, P5 = "3 · 같은 조건으로 재기", "4 · 결과 읽기", "5 · 불공평한 비교"
load = lambda n: json.loads((SRC / n).read_text(encoding="utf-8"))  # noqa: E731
cases = load("cases.json")
RES = {"4b": load("result-qwen3-4b-instruct-2507-q4_K_M.json"), "2b": load("result-qwen3.5-2b.json"), "0.8b": load("result-qwen3.5-0.8b.json")}
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


T = '''
from statistics import mean, median

times = [2.3, 0.31, 0.33, 0.32, 0.34]  # 첫 값은 모델을 불러온 호출이에요
print(f"문의 하나 {%s:.2f}초")
'''
cell("t1", "t", 10, P3, "불러오는 시간을 빼고 재요", T % "mean(times)", fix=T % "median(times[1:])", wrong=[T % "median(times[:1])", T % "mean(times[:-1])"],
     hint="고쳐 보는 칸이에요. 연습용으로 만든 시간 다섯 개예요. 첫 값을 빼고(`times[1:]`) 가운뎃값(`median`)을 구하세요.")
DATA = "import random\n\nanswers = {}\n".replace("answers = {}", f"answers = {[c['answer'] for c in cases]!r}") + "models = {\n" + "".join(f"    {k!r}: {v['answers']!r},\n" for k, v in RES.items()) + "}\n" + f"texts = {[c['text'] for c in cases]!r}\n"
cell("d0", "d", 12, P4, "준비", DATA, hidden=True)
D1 = '''
for name, picked in models.items():
    ok = [p == a for p, a in zip(picked, answers)]
    print(name, "쉬운 문의", sum(ok[:20]), "헷갈리는 문의", sum(ok[%s]))
'''
cell("d1", "d", 12, P4, "쉬운 문의와 헷갈리는 문의를 나눠 세요", D1 % ":20", fix=D1 % "20:", wrong=[D1 % ":"],
     hint="고쳐 보는 칸이에요. 앞의 20개가 쉬운 문의, 뒤의 20개가 헷갈리는 문의예요. 두 번째 수가 뒤의 20개를 세게 고치세요.")
D2 = '''
for name, picked in models.items():
    print(name, picked.count("%s"))
'''
cell("d2", "d", 14, P4, "한 번도 안 고른 분류를 찾아요", D2 % "배송", fix=D2 % "기타", wrong=[D2 % "교환", D2 % "결제"],
     hint="고쳐 보는 칸이에요. 모델마다 `배송`이라고 답한 수예요. 분류 이름을 바꿔 가며 어떤 모델이 0번 고른 분류를 찾으세요.")
D3 = '''
first, second = models["4b"], models["2b"]
only_first = only_second = 0
for x, y, a in zip(first, second, answers):
    if x %s y:
        only_first += x == a
        only_second += y == a
print("4b만", only_first, "2b만", only_second)
'''
cell("d3", "d", 15, P4, "한쪽만 맞힌 문의를 세요", D3 % "==", fix=D3 % "!=", wrong=[D3.replace("if x %s y:", "if x != a:")],
     hint="고쳐 보는 칸이에요. 두 모델이 같은 답을 한 문의를 세고 있어요. 답이 갈린 문의만 세게 비교 기호를 고치세요.")
D4 = '''
def chance(more, less, tries=20_000):
    rng = random.Random(7)
    total, hits = more + less, 0
    for _ in range(tries):
        a = sum(rng.random() < 0.5 for _ in range(total))
        hits += max(a, total - a) >= more
    return hits / tries


share = chance(%s)
print("우연으로 보기 어려워요" if share < 0.05 else "우연일 수 있어요")
'''
cell("d4", "d", 15, P4, "4b와 0.8b의 차이도 우연일까요", D4 % "6, 2", fix=D4 % "12, 1", wrong=[D4 % "9, 2"],
     hint="고쳐 보는 칸이에요. 지금은 4b와 2b의 6 대 2예요. 4b와 0.8b의 12 대 1로 바꿔 보세요. 0.05는 우연으로 볼지 가르는 데 흔히 쓰는 기준이에요.")
N = '''
runs = {"4b": [1.2, 2.3, 1.8], "2b": [1.0, 3.3, 0.9], "0.8b": [4.5, 1.5, 0.6]}
for name, load in runs.items():
    print(name, %s)
'''
cell("n1", "n", 17, P5, "불러오기 시간을 범위로 적어요", N % 'f"{load[0]}초"', fix=N % 'f"{min(load)}~{max(load)}초"', wrong=[N % 'f"{load[0]}~{load[-1]}초"'],
     hint="고쳐 보는 칸이에요. 첫 번째로 잰 값만 적었어요. `min`과 `max`로 `1.2~2.3초`처럼 범위를 적으세요.")
build(HERE, "src/result-*.json의 실제 답(Ollama 0.40.25, 2026-12-23). 실습 칸은 모델을 부르지 않아요", C)
