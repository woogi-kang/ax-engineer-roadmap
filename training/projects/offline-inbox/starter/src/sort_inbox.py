import csv
from pathlib import Path

from model import ask_label

DATA = Path(__file__).parent.parent / "data"


def read_inbox():
    with open(DATA / "inbox.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# 1단계: 확률 딕셔너리에서 가장 높은 분류와 그 확률을 돌려줘요. 예: ("배송", 0.998)
def best(probs): ...


# 1단계: split이 같은 문의만 골라 물어보고, 줄마다 label과 p(확률)를 더해 돌려줘요
def sort_all(split): ...


if __name__ == "__main__":
    rows = sort_all("연습")
    for row in rows:
        mark = "O" if row["label"] == row["answer"] else "X"
        print(f"{mark} {row['p']:.3f} {row['label']} (정답 {row['answer']}) {row['text']}")
    right = sum(row["label"] == row["answer"] for row in rows)
    print(f"맞힌 문의 {right}/{len(rows)}")
