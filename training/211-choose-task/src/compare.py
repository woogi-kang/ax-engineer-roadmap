import sys
import time

from decide import decide
from extract import read_order
from judge import by_model
from messages import NEW, PRACTICE, TODAY
from rules import by_rule


def by_both(text: str) -> str:
    """모델은 주문 항목만 뽑고, 판정은 코드가 해요."""
    order = read_order(text)
    if order is None:
        return "사람"  # 모델이 못 읽은 글은 사람이 봐요
    return decide(order, TODAY)[0]


def score(name: str, judge, rows: list[tuple[str, str]]) -> None:
    right, wrong_accept, start = 0, 0, time.perf_counter()
    print(f"===== {name} =====")
    for text, answer in rows:
        got = judge(text)
        if got == answer:
            right += 1
            continue
        if got == "접수":
            wrong_accept += 1
        print(f"X 정답 {answer} · 나온 답 {got} · {text}")
    seconds = (time.perf_counter() - start) / len(rows)
    print(f"맞음 {right}/{len(rows)}, 잘못 접수 {wrong_accept}건, 한 건에 {seconds:.1f}초\n")


if __name__ == "__main__":
    rows = NEW if "new" in sys.argv[1:] else PRACTICE
    score("낱말 규칙", by_rule, rows)
    score("모델이 판정까지", by_model, rows)
    score("모델은 뽑고 코드가 판정", by_both, rows)
