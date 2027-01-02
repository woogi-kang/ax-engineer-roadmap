import json
import zlib
from pathlib import Path

import ollama

from config import CANARY_PROMPT, MODEL, STABLE_PROMPT

HERE = Path(__file__).resolve().parent
REVIEWS = json.loads((HERE / "data" / "reviews.json").read_text(encoding="utf-8"))
PERCENT_FILE = HERE / "canary.json"  # 새 버전을 쓸 고객의 비율. 0이면 모두 지금 버전을 써요


def load_percent() -> int:
    # 요청마다 다시 읽어요. 프로그램을 켜 둔 채 숫자를 바꿔도 다음 요청부터 적용돼요.
    try:
        return int(json.loads(PERCENT_FILE.read_text(encoding="utf-8"))["percent"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0  # 파일이 없거나 깨지면 모두 지금 버전을 써요


def pick_version(customer_id: str) -> str:
    # 같은 고객은 항상 같은 버전을 써요. hash()는 실행할 때마다 달라서 crc32를 써요.
    bucket = zlib.crc32(customer_id.encode()) % 100
    if bucket < load_percent():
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


if __name__ == "__main__":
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
        print(f"{version}: 고객 {len(rows)}명, 맞힘 {correct}")
