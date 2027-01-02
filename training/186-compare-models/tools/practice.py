"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (practice.json을 다시 써요)

모델은 실행하지 않아요. src/result-*.json에 저장한 세 모델의 실제 답과 정답을 숨은 코드에 넣고, 수강생은 채점하고 비교하는 코드를 고쳐요.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from practice_cells import build  # noqa: E402

SRC = HERE.parent / "src"
P3, P4, P5 = "3 · 같은 조건으로 재기", "4 · 결과 읽기", "5 · 잘못된 비교"
load = lambda n: json.loads((SRC / n).read_text(encoding="utf-8"))  # noqa: E731
cases = load("cases.json")
RES = {"4b": load("result-qwen3-4b-instruct-2507-q4_K_M.json"), "2b": load("result-qwen3.5-2b.json"), "0.8b": load("result-qwen3.5-0.8b.json")}
C = []


def cell(id, chain, page, part, title, code, **kw):
    C.append({"id": id, "chain": chain, "page": page, "part": part, "title": title, "code": code.strip("\n"),
              **{k: ([x.strip("\n") for x in v] if k == "wrong" else v.strip("\n") if isinstance(v, str) else v) for k, v in kw.items()}})


T = '''
from statistics import mean, median

times = [2.3, 0.31, 0.33, 0.32, 0.34]  # 첫 값에는 모델을 메모리에 올린 시간이 들어 있어요
print(f"문의 하나 {%s:.2f}초")
'''
cell("t1", "t", 10, P3, "첫 호출을 빼고 중앙값 구하기", T % "mean(times)", fix=T % "median(times[1:])", wrong=[T % "median(times[:1])", T % "mean(times[:-1])"],
     hint="연습용으로 만든 시간 다섯 개예요. 지금은 첫 값까지 넣어 평균을 내고 있어요. 첫 값을 빼고(`times[1:]`) 중앙값(`median`)을 구하도록 고쳐 보세요.")
DATA = "import random\n\nanswers = {}\n".replace("answers = {}", f"answers = {[c['answer'] for c in cases]!r}") + "models = {\n" + "".join(f"    {k!r}: {v['answers']!r},\n" for k, v in RES.items()) + "}\n" + f"texts = {[c['text'] for c in cases]!r}\n"
cell("d0", "d", 12, P4, "준비", DATA, hidden=True)
D1 = '''
for name, picked in models.items():
    ok = [p == a for p, a in zip(picked, answers)]
    print(name, "쉬운 문의", sum(ok[:20]), "헷갈리는 문의", sum(ok[%s]))
'''
cell("d1", "d", 12, P4, "쉬운 문의와 헷갈리는 문의 나눠 세기", D1 % ":20", fix=D1 % "20:", wrong=[D1 % ":"],
     hint="앞의 20개가 쉬운 문의, 뒤의 20개가 헷갈리는 문의예요. 지금은 두 숫자가 모두 앞의 20개를 세요. 두 번째 숫자가 뒤의 20개를 세도록 고쳐 보세요.")
D2 = '''
for name, picked in models.items():
    print(name, picked.count("%s"))
'''
cell("d2", "d", 14, P4, "한 번도 고르지 않은 분류 찾기", D2 % "배송", fix=D2 % "기타", wrong=[D2 % "교환", D2 % "결제"],
     hint="모델마다 `배송`이라고 답한 횟수가 나와요. 분류 이름을 바꿔 가며, 한 모델이 0번 고른 분류를 찾아보세요.")
D3 = '''
first, second = models["4b"], models["2b"]
only_first = only_second = 0
for x, y, a in zip(first, second, answers):
    if x %s y:
        only_first += x == a
        only_second += y == a
print("4b만", only_first, "2b만", only_second)
'''
cell("d3", "d", 15, P4, "한쪽만 맞힌 문의 세기", D3 % "==", fix=D3 % "!=", wrong=[D3.replace("if x %s y:", "if x != a:")],
     hint="지금은 두 모델의 답이 같은 문의를 세고 있어요. 답이 다른 문의만 세도록 비교 연산자를 고쳐 보세요.")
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
cell("d4", "d", 15, P4, "4b와 0.8b의 점수 차이 확인하기", D4 % "6, 2", fix=D4 % "12, 1", wrong=[D4 % "9, 2"],
     hint="지금은 4b와 2b를 비교한 6 대 2가 들어 있어요. 4b와 0.8b를 비교한 12 대 1로 바꿔 보세요. 0.05는 우연인지 판단할 때 자주 쓰는 기준이에요.")
N = '''
runs = {"4b": [1.2, 2.3, 1.8], "2b": [1.0, 3.3, 0.9], "0.8b": [4.5, 1.5, 0.6]}
for name, load in runs.items():
    print(name, %s)
'''
cell("n1", "n", 17, P5, "불러오는 시간을 범위로 적기", N % 'f"{load[0]}초"', fix=N % 'f"{min(load)}~{max(load)}초"', wrong=[N % 'f"{load[0]}~{load[-1]}초"'],
     hint="지금은 첫 번째로 잰 값만 나와요. `min`과 `max`를 써서 `1.2~2.3초`처럼 범위가 나오게 고쳐 보세요.")
build(HERE, "src/result-*.json에 저장한 실제 답(Ollama 0.40.25, 2026-12-23). 여기서는 모델을 실행하지 않아요", C)
