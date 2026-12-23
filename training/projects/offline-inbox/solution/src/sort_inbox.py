import csv
from pathlib import Path

from model import ask_label

DATA = Path(__file__).parent.parent / "data"


def read_inbox():
    with open(DATA / "inbox.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def best(probs):
    label = max(probs, key=probs.get)
    return label, probs[label]


def sort_all(split):
    rows = []
    for row in read_inbox():
        if row["split"] != split:
            continue
        row["label"], row["p"] = best(ask_label(row["text"]))
        rows.append(row)
    return rows


if __name__ == "__main__":
    rows = sort_all("연습")
    for row in rows:
        mark = "O" if row["label"] == row["answer"] else "X"
        print(f"{mark} {row['p']:.3f} {row['label']} (정답 {row['answer']}) {row['text']}")
    right = sum(row["label"] == row["answer"] for row in rows)
    print(f"맞힌 문의 {right}/{len(rows)}")
