import statistics
import sys
import time

import ollama

from compare import RULES, SHAPE, read_json

MODEL = sys.argv[1]
OPTIONS = {"temperature": 0, "num_ctx": 4096, "num_predict": 1000}  # num_predict는 추론 과정과 답을 더한 토큰 수의 상한이에요
cases = read_json("cases.json")[:5]
for name, think in [("추론 과정 끔", False), ("추론 과정 켬", True)]:
    seconds, tokens = [], []
    for case in [cases[0], *cases]:  # 첫 호출에는 모델을 메모리에 올리는 시간이 들어 있어 빼요
        messages = [{"role": "system", "content": RULES}, {"role": "user", "content": case["text"]}]
        start = time.perf_counter()
        response = ollama.chat(model=MODEL, messages=messages, format=SHAPE, think=think, options=OPTIONS)
        seconds.append(time.perf_counter() - start)
        tokens.append(response.eval_count)
    print(f"{name}: 문의 하나 {statistics.median(seconds[1:]):.2f}초, {statistics.median(tokens[1:])}토큰")
