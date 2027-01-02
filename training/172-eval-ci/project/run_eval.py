import json
import sys
from pathlib import Path

import ollama

from config import BASELINE_PROMPT, CURRENT_PROMPT, MIN_SCORE

MODEL = "qwen3:4b-instruct-2507-q4_K_M"
HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data" / "reviews.json").read_text(encoding="utf-8"))


def classify(prompt: str, review: str) -> str:
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": prompt}, {"role": "user", "content": review}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content.strip().strip(".")


def score(prompt_file: str) -> float:
    prompt = (HERE / prompt_file).read_text(encoding="utf-8")
    correct = 0
    for item in DATA:
        got = classify(prompt, item["review"])
        if got == item["label"]:
            correct += 1
        else:
            print(f"  틀림: {item['review']}  기대 {item['label']}, 받음 {got}")
    print(f"{prompt_file}: {correct}/{len(DATA)}")
    return correct / len(DATA)


baseline = score(BASELINE_PROMPT)
current = score(CURRENT_PROMPT)

if current < MIN_SCORE:
    print(f"실패: 지금 프롬프트 점수 {current:.0%}가 기준 {MIN_SCORE:.0%}보다 낮아요.")
    sys.exit(1)
if current < baseline:
    print(f"실패: 지난 버전({baseline:.0%})보다 점수가 내려갔어요({current:.0%}).")
    sys.exit(1)
print(f"통과: {baseline:.0%} → {current:.0%}")
