"""파일을 모델에게 건네면 몇 토큰인지 세요.

    uv run python lab/count.py orders.py
"""

import sys
from pathlib import Path

import httpx2
from ask import MODEL, URL


def count(text):
    body = {
        "model": MODEL,
        "stream": False,
        "messages": [{"role": "user", "content": text}],
        "options": {"num_ctx": 8192, "num_predict": 1},
    }
    res = httpx2.post(URL, json=body, timeout=600)
    res.raise_for_status()
    return res.json()["prompt_eval_count"]


if __name__ == "__main__":
    empty = count("")
    total = 0
    for name in sys.argv[1:]:
        tokens = count(Path(name).read_text(encoding="utf-8")) - empty
        total += tokens
        print(f"{tokens:>6}토큰  {name}")
    print(f"{total:>6}토큰  모두")
