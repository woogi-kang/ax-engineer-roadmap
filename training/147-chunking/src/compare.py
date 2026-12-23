import math

import ollama

from chunks import MANUAL, split_fixed, split_paragraphs

EMBED_MODEL = "qwen3-embedding:0.6b"
QUESTION = "와이파이 비밀번호는 어디서 봐요?"
SIZE = 60


def cosine(a: list[float], b: list[float]) -> float:
    dot = 0.0
    for i in range(len(a)):
        dot += a[i] * b[i]
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(x * x for x in b)))


def top1(pieces: list[str]) -> tuple[float, str]:
    vectors = ollama.embed(model=EMBED_MODEL, input=pieces).embeddings
    q = ollama.embed(model=EMBED_MODEL, input=[QUESTION]).embeddings[0]
    scored = [(cosine(q, vectors[i]), pieces[i]) for i in range(len(pieces))]
    return max(scored)


fixed = []
paragraphs = []
for path in sorted(MANUAL.glob("*.md")):
    fixed += split_fixed(path.read_text(encoding="utf-8"), SIZE, 0)
    paragraphs += [c["content"] for c in split_paragraphs(path)]

print("질문:", QUESTION)
score, piece = top1(fixed)
print(f"{SIZE}자 조각 1등 ({score:.3f}): {piece}")
score, piece = top1(paragraphs)
print(f"문단 조각 1등 ({score:.3f}): {piece}")
