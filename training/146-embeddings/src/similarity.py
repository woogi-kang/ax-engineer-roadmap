import math

import ollama

EMBED_MODEL = "qwen3-embedding:0.6b"


def cosine(a: list[float], b: list[float]) -> float:
    """두 벡터가 같은 쪽을 가리킬수록 1에 가까워요."""
    dot = 0.0
    for i in range(len(a)):
        dot += a[i] * b[i]
    size_a = math.sqrt(sum(x * x for x in a))
    size_b = math.sqrt(sum(x * x for x in b))
    return dot / (size_a * size_b)


SENTENCES = [
    "유모차는 1층 어디든 들어올 수 있어요.",
    "반려동물은 1층 테라스 자리에서만 함께하실 수 있어요.",
    "생일이 있는 달에는 케이크 한 조각을 20% 할인해 드려요.",
    "도장 열 개를 모으면 아메리카노 한 잔을 무료로 드려요.",
    "매달 첫째 월요일은 정기 휴무예요.",
    "치즈 케이크와 스콘에는 밀과 달걀이 들어가요.",
]
QUESTIONS = ["애기 데리고 가도 되나요?", "생일인 달에 할인이 있나요?", "강아지랑 같이 가도 돼요?"]

if __name__ == "__main__":
    sentence_vectors = ollama.embed(model=EMBED_MODEL, input=SENTENCES).embeddings

    for q in QUESTIONS:
        q_vector = ollama.embed(model=EMBED_MODEL, input=[q]).embeddings[0]
        scored = []
        for i in range(len(SENTENCES)):
            scored.append((cosine(q_vector, sentence_vectors[i]), SENTENCES[i]))
        scored = sorted(scored, reverse=True)
        print("질문:", q)
        for score, sentence in scored[:3]:
            print(f"  {score:.3f}  {sentence}")
        print()
