"""eval_answer.py가 남긴 결과 파일을 읽어 정답을 세고, 두 번 돌린 결과가 어디서 달라졌는지 비교해요."""

import json
import sys
from pathlib import Path

from eval_set import ANSWERS
from rag import NOT_FOUND


def load(path: str) -> dict[str, dict]:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    return {row["question"]: row for row in rows}


def is_correct(question: str, reply: str) -> bool:
    """사람이 적은 짧은 정답 가운데 하나라도 답에 들어 있으면 맞은 거예요."""
    return any(word in reply for word in ANSWERS[question])


def grounded(row: dict) -> str:
    """심판의 판정이에요. "없음"으로 답한 질문은 심판에게 묻지 않아서 "-"예요."""
    return next((mark.split()[1] for mark in row["marks"] if mark.startswith("근거")), "-")


def report(path: str) -> None:
    rows = [row for row in load(path).values() if row["question"] in ANSWERS]
    table = {}
    for row in rows:
        key = (grounded(row), is_correct(row["question"], row["answer"]))
        table[key] = table.get(key, 0) + 1
    print(f"== {path} ==")
    print(f"짧은 정답이 든 답: {sum(n for (label, ok), n in table.items() if ok)}/{len(rows)}")
    for label in ("예", "아니요"):
        print(f"근거 {label}: 정답 O {table.get((label, True), 0)}, 정답 X {table.get((label, False), 0)}")
    for row in rows:
        if not is_correct(row["question"], row["answer"]) and row["answer"] != NOT_FOUND:
            print(f"  틀린 답: {row['question']} → {row['answer']} (근거 {grounded(row)})")


if __name__ == "__main__":
    for path in sys.argv[1:]:
        report(path)
    if len(sys.argv) == 3:
        first, second = load(sys.argv[1]), load(sys.argv[2])
        print("== 심판의 판정이 바뀐 질문 ==")
        changed = [q for q in first if grounded(first[q]) != grounded(second[q])]
        for question in changed:
            print(f"{question} {grounded(first[question])} → {grounded(second[question])}")
        if not changed:
            print("(없음)")
