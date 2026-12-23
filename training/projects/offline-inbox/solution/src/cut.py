from sort_inbox import sort_all

CUTS = [0.0, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
CUT = 0.9


def count(rows, cut):
    kept = [row for row in rows if row["p"] >= cut]
    wrong = [row for row in kept if row["label"] != row["answer"]]
    return len(kept), len(wrong)


if __name__ == "__main__":
    rows = sort_all("연습")
    print("기준   맡김   틀림   직원에게")
    for cut in CUTS:
        kept, wrong = count(rows, cut)
        print(f"{cut:.2f}   {kept:>4}   {wrong:>4}   {len(rows) - kept:>6}")
    exam = sort_all("채점")
    kept, wrong = count(exam, CUT)
    print(f"채점용 {len(exam)}개, 기준 {CUT}: 맡김 {kept}, 틀림 {wrong}, 직원에게 {len(exam) - kept}")
