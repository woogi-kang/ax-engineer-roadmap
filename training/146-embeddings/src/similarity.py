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
    "제주와 섬 지역은 이틀 더 걸리고 배송비 3,000원이 더 붙어요.",
    "이름을 새긴 상품은 반품할 수 없어요.",
    "생일이 있는 달에는 2,000원 할인 쿠폰을 드려요.",
    "모인 적립금은 1,000원부터 다음 주문에서 쓸 수 있어요.",
    "매달 첫째 월요일은 정기 휴무예요.",
    "스탬프와 지우개에는 천연고무와 향료가 들어가요.",
]
QUESTIONS = ["울릉도까지 배달되나요?", "생일인 달에 할인이 있나요?", "각인한 것도 반품돼요?"]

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
