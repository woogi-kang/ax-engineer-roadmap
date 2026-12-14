"""일일 결제 보고서 실습. 같은 폴더에 orders.csv를 두고 uv run report.py 2026-12-01"""

import argparse
import csv
from datetime import date
from pathlib import Path


FOLDER = Path(__file__).resolve().parent


def check_date(value):
    try:
        if date.fromisoformat(value).isoformat() == value:
            return
    except ValueError:
        pass
    raise ValueError("날짜를 YYYY-MM-DD 형식으로 확인해 주세요.")


def build_report(path, day):
    check_date(day)
    seen = {}
    paid = cancelled = duplicates = total = 0
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, None) != ["date", "order_id", "status", "amount"]:
            raise ValueError("첫 줄은 date,order_id,status,amount 순서여야 해요.")

        for row in rows:
            line = rows.line_num
            if len(row) != 4:
                raise ValueError(f"{line}행의 열이 4개인지 확인해 주세요.")
            order_day, order_id, status, amount = (cell.strip() for cell in row)
            try:
                check_date(order_day)
            except ValueError as error:
                raise ValueError(f"{line}행의 {error}") from error
            if not order_id or status not in ("PAID", "CANCELLED"):
                raise ValueError(f"{line}행의 주문 번호와 상태를 확인해 주세요.")
            if not (amount.isascii() and amount.isdecimal() and int(amount) > 0):
                raise ValueError(f"{line}행의 금액은 원 단위의 양의 정수여야 해요.")

            # 날짜가 달라도 같은 주문 번호에 다른 값이 있으면 집계를 멈춰요.
            order = (order_day, status, int(amount))
            if order_id in seen:
                if seen[order_id] != order:
                    raise ValueError(f"{line}행의 {order_id} 주문이 앞선 기록과 달라요.")
                if order_day == day:
                    duplicates += 1
                continue
            seen[order_id] = order

            if order_day != day:
                continue
            if status == "CANCELLED":
                cancelled += 1
            else:
                paid += 1
                total += int(amount)

    if paid + cancelled == 0:
        raise ValueError(f"{day} 주문이 없어요. 원본 날짜와 수집 상태를 확인해 주세요.")
    return (
        f"{day} 결제 보고서\n"
        f"결제 {paid}건 · 합계 {total:,}원\n"
        f"취소 {cancelled}건 · 중복 {duplicates}행 제외\n"
    )


def save_report(path, report):
    # x 모드는 이미 있는 보고서를 덮어쓰지 않아요.
    try:
        with path.open("x", encoding="utf-8") as output:
            output.write(report)
    except FileExistsError:
        if path.read_text(encoding="utf-8") != report:
            raise ValueError(f"집계 결과가 달라요. 기존 파일({path.name})을 보존했어요.")
        print(f"변경 없음 · {path.name}")
    else:
        print(f"저장 완료 · {path.name}")


def main():
    parser = argparse.ArgumentParser(description="일일 결제 보고서 만들기")
    parser.add_argument("day", help="영업일 YYYY-MM-DD")
    day = parser.parse_args().day
    try:
        report = build_report(FOLDER / "orders.csv", day)
        save_report(FOLDER / f"sales-{day}.txt", report)
        print(report, end="")
    except (ValueError, OSError, csv.Error) as error:
        raise SystemExit(f"집계 중단 · {error}") from error


if __name__ == "__main__":
    main()
