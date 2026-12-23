"""가상의 반품 문의를 분류해 봐요. API 호출과 고객 발송은 없어요."""

import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW_MINUTES = 3
CORRECTION_MINUTES = 6


def read_rows(filename):
    rows = {}
    with (HERE / filename).open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            key = row["id"]
            if not key or key in rows:
                raise ValueError(f"{filename}의 문의 번호가 비었거나 중복됐어요.")
            rows[key] = row
    return rows


def route(ticket, mode, threshold):
    # 반환값은 처리 경로와 모델에 맡길 건인지 여부예요.
    if ticket["channel"] == "도움말":
        return "안내", False
    if ticket["channel"] != "채팅" or mode not in {"외부", "사내"}:
        return "검토", False

    # 예시 출력을 읽기 전에 문의를 보낼 수 있는 곳부터 확인해요.
    scope = ticket["scope"]
    if scope != "외부허용" and not (mode == "사내" and scope == "사내전용"):
        return "검토", False

    label = ticket.get("mock_label")
    score = ticket.get("mock_score") or ""
    if label != "안내" or not (len(score) <= 3 and score.isascii() and score.isdigit()):
        return "검토", True
    if threshold <= int(score) <= 100:
        return "안내", True
    return "검토", True


def evaluate(tickets, answers, mode, threshold):
    automatic = 0
    model_cases = 0
    errors = []
    for key, ticket in tickets.items():
        decision, uses_model = route(ticket, mode, threshold)
        model_cases += int(uses_model)
        if decision == "안내":
            automatic += 1
            if answers[key]["expected"] == "검토":
                errors.append(key)
    reviews = len(tickets) - automatic
    minutes = reviews * REVIEW_MINUTES + len(errors) * CORRECTION_MINUTES
    print(f"{mode} | 모델 대상 {model_cases} | 자동 안내 {automatic} | 검토 {reviews}"
          f" | 오안내 {len(errors)} | 담당자 {minutes}분")
    for key in errors:
        print(f"  {key}  {answers[key]['reason']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=int, default=90, help="자동 안내 기준점 (0~100)")
    parser.add_argument("--tickets", default="tickets.csv", help="문의 파일 이름")
    parser.add_argument("--answers", default="answers.csv", help="정답 파일 이름")
    args = parser.parse_args()
    threshold = args.threshold
    if not 0 <= threshold <= 100:
        parser.error("기준점은 0부터 100까지의 정수로 넣어 주세요.")

    tickets = read_rows(args.tickets)
    answers = read_rows(args.answers)
    if not tickets or tickets.keys() != answers.keys():
        raise ValueError("문의와 정답 파일의 번호가 같은지 확인해 주세요.")
    if any(row["expected"] not in {"안내", "검토"} for row in answers.values()):
        raise ValueError("정답은 안내 또는 검토로 적어 주세요.")

    print(f"기준 {threshold}점 | 전부 수동 검토 시 {len(tickets) * REVIEW_MINUTES}분")
    for mode in ("규칙", "외부", "사내"):
        evaluate(tickets, answers, mode, threshold)


if __name__ == "__main__":
    main()
