import json
import statistics
import sys
import time

import ollama

LABELS = ["배송", "교환", "결제", "기타"]
RULES = """손님 문의를 읽고 분류 하나를 골라요.
- 배송: 배송 상태, 도착 예정일, 배송지 변경, 배송 지연이나 분실
- 교환: 받은 물건을 다른 물건이나 새 물건으로 바꾸고 싶음
- 결제: 결제 오류, 이중 결제, 환불, 영수증, 할인과 쿠폰
- 기타: 위 셋에 해당하지 않는 문의"""
SHAPE = {
    "type": "object",
    "properties": {"label": {"type": "string", "enum": LABELS}},
    "required": ["label"],
}


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def ask(model, text):
    """문의 하나를 보내고 (분류, 걸린 초, 초당 토큰)을 반환해요"""
    start = time.perf_counter()
    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": text},
        ],
        format=SHAPE,
        think=False,
        options={"temperature": 0, "num_ctx": 4096},
    )
    seconds = time.perf_counter() - start
    speed = response.eval_count / (response.eval_duration / 1_000_000_000)
    try:
        label = json.loads(response.message.content)["label"]
    except (json.JSONDecodeError, KeyError):
        label = "형식 오류"
    return label, seconds, speed


def measure(model, cases):
    """첫 호출로 모델을 메모리에 올리고, 그다음 문의마다 걸린 시간을 재요"""
    start = time.perf_counter()
    ask(model, "안녕하세요")
    load = time.perf_counter() - start
    rows = [(case, *ask(model, case["text"])) for case in cases]
    memory = [m.size for m in ollama.ps().models if m.model == model][0]
    return {
        "model": model,
        "right": sum(label == case["answer"] for case, label, _, _ in rows),
        "broken": sum(label == "형식 오류" for _, label, _, _ in rows),
        "load": round(load, 1),
        "seconds": round(statistics.median(r[2] for r in rows), 2),
        "speed": round(statistics.median(r[3] for r in rows)),
        "memory": round(memory / 1_000_000_000, 1),
        "answers": [label for _, label, _, _ in rows],
    }


if __name__ == "__main__":
    cases = read_json("cases.json")
    for model in sys.argv[1:]:
        result = measure(model, cases)
        name = model.replace(":", "-").replace("/", "-")
        with open(f"result-{name}.json", "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False)
        print(
            f"{model}\n  맞힌 문의 {result['right']}/{len(cases)}  형식 오류 {result['broken']}"
            f"  불러오기 {result['load']}초  문의 하나 {result['seconds']}초"
            f"  초당 {result['speed']}토큰  메모리 {result['memory']}GB"
        )
