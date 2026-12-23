from sort_inbox import sort_all

CUTS = [0.0, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
CUT = None  # 2단계: 표를 보고 고른 기준을 적어요


# 2단계: 기준 이상이라 모델에 맡긴 문의 수와, 그 가운데 틀린 수를 돌려줘요
def count(rows, cut): ...


if __name__ == "__main__":
    rows = sort_all("연습")
    print("기준   맡김   틀림   직원에게")
    for cut in CUTS:
        kept, wrong = count(rows, cut)
        print(f"{cut:.2f}   {kept:>4}   {wrong:>4}   {len(rows) - kept:>6}")
    # 3단계: CUT을 정한 뒤, 기준을 고를 때 쓰지 않은 채점용 문의에 count()를 한 번만 돌려 찍어요
