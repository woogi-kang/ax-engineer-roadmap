import csv

from cut import CUT
from sort_inbox import DATA, sort_all


# 4단계: 기준 이상이면 "자동", 아니면 "직원 확인"을 돌려줘요
def where(p): ...


def save(name, rows):
    with open(DATA / name, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "label", "p", "text"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    rows = sort_all("채점")
    auto, review = [], []
    # 4단계: where()로 나눠 두 리스트에 담고, review는 확률이 낮은 문의가 앞에 오게 늘어놓아요
    save("auto.csv", auto)
    save("review.csv", review)
    print(f"자동 {len(auto)}개, 직원 확인 {len(review)}개")
    for row in review[:3]:
        print(f"  {row['p']:.3f} {row['label']} {row['text']}")
