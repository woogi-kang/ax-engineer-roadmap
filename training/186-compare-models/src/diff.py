import sys

from compare import read_json

cases = read_json("cases.json")
a, b = [read_json(path) for path in sys.argv[1:3]]
only_a = only_b = 0
for case, x, y in zip(cases, a["answers"], b["answers"]):
    if x == y:
        continue
    only_a += x == case["answer"]
    only_b += y == case["answer"]
    print(f"정답 {case['answer']} · {x} / {y} · {case['text']}")
print()
print(f"{a['model']}만 맞힌 문의 {only_a}개, {b['model']}만 맞힌 문의 {only_b}개")
