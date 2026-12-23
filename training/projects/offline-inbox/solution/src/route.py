import csv

from cut import CUT
from sort_inbox import DATA, sort_all


def where(p):
    if p >= CUT:
        return "자동"
    return "직원 확인"


def save(name, rows):
    with open(DATA / name, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "label", "p", "text"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    rows = sort_all("채점")
    auto, review = [], []
    for row in rows:
        if where(row["p"]) == "자동":
            auto.append(row)
        else:
            review.append(row)
    review.sort(key=lambda row: row["p"])
    save("auto.csv", auto)
    save("review.csv", review)
    print(f"자동 {len(auto)}개, 직원 확인 {len(review)}개")
    for row in review[:3]:
        print(f"  {row['p']:.3f} {row['label']} {row['text']}")
