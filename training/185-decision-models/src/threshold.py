import json

with open("answers.json", encoding="utf-8") as f:
    rows = json.load(f)

print("기준   맡긴 문의   맞힌 문의   사람에게")
for cut in [0.0, 0.6, 0.8, 0.9, 0.95]:
    kept = [row for row in rows if row["p"] >= cut]
    right = [row for row in kept if row["model"] == row["answer"]]
    print(f"{cut:.2f}   {len(kept):>6}개   {len(right):>6}개   {len(rows) - len(kept):>5}개")

print()
print("확률이 0.9 이상인데 틀린 문의")
for row in rows:
    if row["p"] >= 0.9 and row["model"] != row["answer"]:
        print(f"  {row['p']:.3f} {row['model']} (정답 {row['answer']}) {row['text']}")
