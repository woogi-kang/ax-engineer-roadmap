import json
import zlib
from pathlib import Path

import ollama

from config import CANARY_PERCENT, CANARY_PROMPT, MODEL, STABLE_PROMPT

HERE = Path(__file__).resolve().parent
REVIEWS = json.loads((HERE / "data" / "reviews.json").read_text(encoding="utf-8"))


def pick_version(customer_id: str) -> str:
    # 같은 손님은 늘 같은 판을 받아요. hash()는 실행마다 달라서 crc32를 써요.
    bucket = zlib.crc32(customer_id.encode()) % 100
    if bucket < CANARY_PERCENT:
        return CANARY_PROMPT
    return STABLE_PROMPT


def classify(version: str, review: str) -> str:
    prompt = (HERE / "prompts" / f"classify_{version}.txt").read_text(encoding="utf-8")
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "system", "content": prompt}, {"role": "user", "content": review}],
        options={"temperature": 0, "seed": 7},
    )
    return response.message.content.strip().strip(".")


log = []
for number, item in enumerate(REVIEWS, start=1):
    customer_id = f"C-{number:03d}"
    version = pick_version(customer_id)
    got = classify(version, item["review"])
    record = {"customer": customer_id, "prompt": version, "model": MODEL, "correct": got == item["label"]}
    log.append(record)
    print(json.dumps(record, ensure_ascii=False))

print()
for version in [STABLE_PROMPT, CANARY_PROMPT]:
    rows = [row for row in log if row["prompt"] == version]
    correct = sum(row["correct"] for row in rows)
    print(f"{version}: 손님 {len(rows)}명, 맞힘 {correct}")
