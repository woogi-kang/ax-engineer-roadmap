"""상태 코드가 200인데 쓸 수 없는 답을 골라 출력해요."""

import json

import httpx2

from ask import HEADERS, MODEL_URL, make_payload

with open("reviews.jsonl", encoding="utf-8") as f:
    reviews = {r["id"]: r["text"] for r in map(json.loads, f)}
with httpx2.Client(base_url=MODEL_URL, headers=HEADERS, timeout=30) as client:
    for number in (1, 32, 200, 252):
        response = client.post("/chat/completions", json=make_payload(reviews[number]))
        choice = response.json()["choices"][0]
        print(f"{number}번 · {response.status_code} · finish_reason={choice['finish_reason']}")
        print("  content:", choice["message"]["content"])
        print("  refusal:", choice["message"]["refusal"])
