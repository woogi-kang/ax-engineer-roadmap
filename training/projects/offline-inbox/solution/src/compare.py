from cut import CUT
from model import RECORDED
from sort_inbox import sort_all

OTHER = RECORDED["other"]  # {문의: qwen3 4B가 고른 분류}

if __name__ == "__main__":
    for split in ["연습", "채점"]:
        rows = sort_all(split)
        d3 = sum(row["label"] == row["answer"] for row in rows)
        qwen = sum(OTHER[row["text"]] == row["answer"] for row in rows)
        print(f"{split} {len(rows)}개: d3 {d3}개, qwen3 {qwen}개")
        for row in rows:
            other = OTHER[row["text"]]
            if other != row["label"]:
                who = "직원 확인" if row["p"] < CUT else "자동"
                print(f"  정답 {row['answer']} · d3 {row['label']} {row['p']:.3f} ({who}) · qwen3 {other} · {row['text']}")
