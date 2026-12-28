import csv
import time
from datetime import date
from pathlib import Path

from decide import decide
from extract import read_order
from replies import bakery_line, draft

TODAY = date(2026, 3, 10)
INBOX = Path("data/inbox.txt")
CHOICES = {"1": "그대로", "2": "고쳐서", "3": "직접 씀"}


def main():
    print("이 시연은 아무 데도 보내지 않아요. 답장은 복사해서 직접 보내요.\n")
    texts = INBOX.read_text(encoding="utf-8").splitlines()
    log, bakery = [], []
    for number, text in enumerate(texts, start=1):
        order = read_order(text)
        if order is None:
            kind, why, reply = "사람", "못 읽음", "글을 읽지 못했어요. 직접 답해요."
        else:
            kind, why = decide(order, TODAY)
            reply = draft(order, kind, why)
        print(f"[{number}/{len(texts)}] {text}")
        print(f"  판정: {kind} {why}".rstrip())
        print(f"  {'할 일' if kind == '사람' else '초안'}: {reply}")
        start = time.perf_counter()
        choice = ""
        if kind == "사람":
            input("  직접 답한 뒤 Enter > ")
            choice = "3"
        while choice not in CHOICES:
            choice = input("  1 그대로  2 고쳐서  3 직접 씀 > ").strip()
        seconds = time.perf_counter() - start
        log.append([number, kind, CHOICES[choice], round(seconds)])
        if kind == "접수" and choice == "1":
            bakery.append(bakery_line(order))
        print()

    with open("demo_log.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["number", "kind", "choice", "seconds"])
        writer.writerows(log)
    Path("bakery.txt").write_text("\n".join(bakery) + "\n", encoding="utf-8")

    drafts = [row for row in log if row[1] != "사람"]
    used = [row for row in drafts if row[2] == "그대로"]
    print(f"초안 {len(drafts)}개 가운데 그대로 쓴 것 {len(used)}개, 사람에게 넘긴 글 {len(log) - len(drafts)}개")
    print("제빵 담당에게 줄 목록은 bakery.txt에 있어요.")


if __name__ == "__main__":
    main()
