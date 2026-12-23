"""기준을 고른 문의와 안 고른 문의에서 점수가 얼마나 다른지 봐요. 모델은 부르지 않아요"""
import json
import random

CUTS = [0.0, 0.6, 0.8, 0.9, 0.95]


def score(rows, cut):
    """기준 이상인 문의 수와 그중 맞힌 수"""
    kept = [row for row in rows if row["p"] >= cut]
    return len(kept), sum(row["model"] == row["answer"] for row in kept)


def pick(rows, goal=0.9):
    """맡긴 문의의 90% 이상을 맞히는 가장 낮은 기준"""
    for cut in CUTS:
        kept, right = score(rows, cut)
        if kept and right / kept >= goal:
            return cut
    return None


if __name__ == "__main__":
    with open("answers.json", encoding="utf-8") as f:
        rows = json.load(f)
    print("40개로 고른 기준:", pick(rows), score(rows, pick(rows)))

    gaps = []
    for seed in range(200):
        mixed = rows[:]
        random.Random(seed).shuffle(mixed)
        choose, check = mixed[:20], mixed[20:]
        cut = pick(choose)
        if cut is None or score(check, cut)[0] == 0:
            continue
        kept, right = score(choose, cut)
        kept2, right2 = score(check, cut)
        gaps.append(right / kept - right2 / kept2)
    print(f"20개씩 나눠 {len(gaps)}번: 고른 쪽이 평균 {sum(gaps) / len(gaps):.1%}p 높아요")
