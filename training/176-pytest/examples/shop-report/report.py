import argparse
import os
import sys


# 한 줄을 (상품, 가격, 수량)으로 바꿔요. 틀린 줄은 bad에 모아요
def read_orders(lines):
    orders = []
    bad = []
    for line in lines:
        parts = line.split()
        if len(parts) == 3 and parts[1].isdecimal() and parts[2].isdecimal():
            orders.append((parts[0], int(parts[1]), int(parts[2])))
        else:
            bad.append(line.strip())
    return orders, bad


# 상품마다 팔린 금액을 모두 더해요
def sales_by_product(orders):
    sales = {}
    for product, price, qty in orders:
        sales[product] = sales.get(product, 0) + price * qty
    return sales


# 기준 금액 이상 팔린 상품만 남겨요
def at_least(sales, minimum):
    return {product: won for product, won in sales.items() if won >= minimum}


def main():
    parser = argparse.ArgumentParser(description="주문 파일을 읽어 상품별 매출을 출력해요")
    parser.add_argument("file", help="주문 파일 이름. -를 적으면 파이프로 받아요")
    parser.add_argument("--min", type=int, default=os.environ.get("REPORT_MIN", "0"),
                        help="이 금액 이상 팔린 상품만 출력해요")
    parser.add_argument("--total", action="store_true", help="합계만 출력해요")
    args = parser.parse_args()

    if args.file == "-":
        orders, bad = read_orders(sys.stdin)
    elif os.path.exists(args.file):
        with open(args.file, encoding="utf-8") as f:
            orders, bad = read_orders(f)
    else:
        print("파일이 없어요:", args.file, file=sys.stderr)
        sys.exit(1)

    for line in bad:
        print("건너뜀:", line, file=sys.stderr)

    sales = at_least(sales_by_product(orders), args.min)
    if args.total:
        print(sum(sales.values()))
    else:
        for product, won in sales.items():
            print(product, won)


if __name__ == "__main__":
    main()
