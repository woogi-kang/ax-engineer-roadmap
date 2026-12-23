"""recorded.json을 만들어요. d3:2b의 확률과, 견줄 qwen3 4b의 답을 실제로 받아요.
답을 다시 받을 때 photos만 적으면 사진만 받아요.
실행: uv run --no-project --python 3.13 --with ollama==0.6.5 python tools/record.py (Ollama와 두 모델이 있어야 해요)"""
import csv
import json
import sys
from pathlib import Path

import ollama

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "starter" / "src"
sys.path.insert(0, str(SRC))
if not (SRC / "recorded.json").exists():
    (SRC / "recorded.json").write_text("{}", encoding="utf-8")
import model  # noqa: E402
from labels import LABELS  # noqa: E402

model.LIVE = True
QWEN = "qwen3:4b-instruct-2507-q4_K_M"
RULES = "꽃집에 온 문의를 읽고 분류 하나를 골라요.\n" + "\n".join(f"- {k}: {v}" for k, v in LABELS.items())
SHAPE = {"type": "object", "properties": {"label": {"type": "string", "enum": list(LABELS)}}, "required": ["label"]}


def qwen(text):
    r = ollama.chat(model=QWEN, messages=[{"role": "system", "content": RULES}, {"role": "user", "content": text}],
                    format=SHAPE, options={"temperature": 0, "num_ctx": 4096})
    return json.loads(r.message.content)["label"]


with open(ROOT / "starter/data/inbox.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
old = json.loads((SRC / "recorded.json").read_text(encoding="utf-8"))
PHOTOS_ONLY = "photos" in sys.argv
labels = old["labels"] if PHOTOS_ONLY else {r["text"]: {k: round(v, 4) for k, v in model.ask_label(r["text"]).items()} for r in rows}
photos = {p.name: round(model.ask_photo(p), 4) for p in sorted((ROOT / "starter/data/photos").glob("*.png"))}
other = old["other"] if PHOTOS_ONLY else {r["text"]: qwen(r["text"]) for r in rows}
doc = {"model": model.MODEL, "other_model": QWEN, "labels": labels, "photos": photos, "other": other}
(SRC / "recorded.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
for split in ("연습", "채점"):
    part = [r for r in rows if r["split"] == split]
    print(split, "d3", sum(max(labels[r["text"]], key=labels[r["text"]].get) == r["answer"] for r in part), "qwen", sum(other[r["text"]] == r["answer"] for r in part), "/", len(part))
for r in rows:
    p = labels[r["text"]]; b = max(p, key=p.get)
    print(r["split"], f"{p[b]:.3f}", b, "O" if b == r["answer"] else "X정답" + r["answer"], "| qwen", other[r["text"]], "|", r["text"])
print(photos)
