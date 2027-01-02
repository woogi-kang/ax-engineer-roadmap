"""146강 슬라이드에만 쓰는 출력을 실제로 받아요. README에 넣을 결과(gen_responses.py)와 따로예요.

    uv run --with ollama tools/gen_slides_extra.py

    146-05  ollama show qwen3-embedding:0.6b
    146-06  작은 2차원 벡터로 cosine() 해 보기 (src/similarity.py의 cosine 그대로)
    146-07  "울릉도까지 배달되나요?"와 섬 지역 배송 문장: 곱해서 더한 값, 두 길이, 코사인
    146-08  질문 셋과 문장 여섯의 점수 전부 (similarity.py의 위에서 세 개 대신 여섯 개)
    146-09  같은 질문 셋을 1강 낱말 검색 방식(w in 문장)으로 여섯 문장에서 찾기 (모델을 호출하지 않아요)
    146-10  ollama list (대화 모델과 임베딩 모델의 크기)

있는 파일은 덮지 않아요. 다시 받으려면 그 파일을 지우고 돌려요.
"""

import math
import subprocess
import sys
from pathlib import Path

import ollama

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "src"
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

sys.path.insert(0, str(SRC))
from similarity import EMBED_MODEL, QUESTIONS, SENTENCES, cosine  # noqa: E402


def save(case_id: str, text: str) -> None:
    path = OUT / f"{case_id}.txt"
    if path.exists():
        print("있어서 건너뜀", case_id)
        return
    path.write_text(text.rstrip() + "\n", encoding="utf-8")
    print("저장", case_id)


if not (OUT / "146-05.txt").exists():
    done = subprocess.run(["ollama", "show", EMBED_MODEL], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    save("146-05", done.stdout + done.stderr)

lines = []
for a, b in (([3, 4], [6, 8]), ([3, 4], [4, 3]), ([1, 0], [0, 1]), ([1, 0], [-1, 0])):
    lines.append(f"cosine({a}, {b}) = {cosine(a, b):.3f}")
save("146-06", "\n".join(lines))

if not (OUT / "146-07.txt").exists() or not (OUT / "146-08.txt").exists():
    s_vecs = ollama.embed(model=EMBED_MODEL, input=SENTENCES).embeddings
    q_vecs = ollama.embed(model=EMBED_MODEL, input=QUESTIONS).embeddings
    a, b = q_vecs[0], s_vecs[0]
    dot = 0.0
    for i in range(len(a)):
        dot += a[i] * b[i]
    size_a = math.sqrt(sum(x * x for x in a))
    size_b = math.sqrt(sum(x * x for x in b))
    save("146-07", f"질문: {QUESTIONS[0]}\n문장: {SENTENCES[0]}\n곱해서 더한 값: {dot:.4f}\n질문 길이: {size_a:.4f}\n문장 길이: {size_b:.4f}\n코사인: {dot / (size_a * size_b):.4f}")
    out = []
    for q, qv in zip(QUESTIONS, q_vecs):
        scored = sorted(((cosine(qv, sv), s) for sv, s in zip(s_vecs, SENTENCES)), reverse=True)
        out.append("질문: " + q)
        out += [f"  {sc:.3f}  {s}" for sc, s in scored]
        out.append("")
    save("146-08", "\n".join(out))

out = []
for q in QUESTIONS:
    words = q.replace("?", "").split()
    out.append("질문: " + q)
    hits = [(s, [w for w in words if w in s]) for s in SENTENCES]
    hits = [(s, h) for s, h in hits if h]
    out += [f"  {len(h)}개 {h}  {s}" for s, h in hits] or ["  겹친 낱말이 있는 문장이 없어요."]
    out.append("")
save("146-09", "\n".join(out))

# 146-10  ollama list (대화 모델과 임베딩 모델의 크기 비교, 다른 모델 줄도 그대로 저장해요)
if not (OUT / "146-10.txt").exists():
    done = subprocess.run(["ollama", "list"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    save("146-10", done.stdout + done.stderr)
