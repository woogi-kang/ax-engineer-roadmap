import random


def chance(more, less, tries=100_000):
    """정확도가 같은 두 모델이 우연히 more 대 less 이상으로 벌어지는 비율"""
    rng = random.Random(7)
    total, hits = more + less, 0
    for _ in range(tries):
        a = sum(rng.random() < 0.5 for _ in range(total))
        hits += max(a, total - a) >= more
    return hits / tries


print(f"6 대 2 이상: {chance(6, 2):.1%}")
print(f"9 대 2 이상: {chance(9, 2):.1%}")
print(f"12 대 1 이상: {chance(12, 1):.1%}")
