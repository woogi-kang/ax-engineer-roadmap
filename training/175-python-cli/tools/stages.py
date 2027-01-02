"""report.py가 바뀌는 단계마다의 코드예요. 슬라이드, 실습 셀, 검사가 모두 이 파일의 코드를 써요.

READ_*, SALES, LEAST는 계산하는 함수이고 나머지는 명령줄을 다루는 부분이에요. STAGES는 단계 이름과 report.py 전체예요.
맨 끝 모양(STAGES["env"])은 examples/shop-report/report.py와 글자까지 같아요(demo.py가 확인해요).

    python3 tools/stages.py env     그 단계의 report.py 전체를 출력해요
"""

ORDERS = {
    "mon.txt": ["스프링노트 4500 2", "볼펜 5000 1", "스프링노트 4500 2", "필통 5500 1"],
    "tue.txt": ["볼펜 5000 3", "스프링노트 4500 1", "필통 5500 2"],
    "wed.txt": ["스프링노트 4500 3", "필통 5500 두개", "볼펜 5000 2"],
}

READ_1 = '''def read_orders(lines):
    orders = []
    for line in lines:
        product, price, qty = line.split()
        orders.append((product, int(price), int(qty)))
    return orders
'''

READ_2 = '''def read_orders(lines):
    orders = []
    bad = []
    for line in lines:
        parts = line.split()
        if len(parts) == 3 and parts[1].isdecimal() and parts[2].isdecimal():
            orders.append((parts[0], int(parts[1]), int(parts[2])))
        else:
            bad.append(line.strip())
    return orders, bad
'''

SALES = '''def sales_by_product(orders):
    sales = {}
    for product, price, qty in orders:
        sales[product] = sales.get(product, 0) + price * qty
    return sales
'''

LEAST = '''def at_least(sales, minimum):
    return {product: won for product, won in sales.items() if won >= minimum}
'''

TAIL_1 = '''with open("mon.txt", encoding="utf-8") as f:
    orders = read_orders(f)

for product, won in sales_by_product(orders).items():
    print(product, won)
'''

P_NEW = 'parser = argparse.ArgumentParser(description="주문 파일을 읽어 상품별 매출을 출력해요")\n'
P_FILE = 'parser.add_argument("file", help="주문 파일 이름")\n'
P_MIN = 'parser.add_argument("--min", type=int, default=0, help="이 금액 이상 팔린 상품만 출력해요")\n'
P_TOTAL = 'parser.add_argument("--total", action="store_true", help="합계만 출력해요")\n'
P_ARGS = "args = parser.parse_args()\n"
OPEN_FLAT = '''
with open(args.file, encoding="utf-8") as f:
    orders = read_orders(f)
'''
SHOW_ALL = '''
for product, won in sales_by_product(orders).items():
    print(product, won)
'''
SHOW_MIN = '''
for product, won in at_least(sales_by_product(orders), args.min).items():
    print(product, won)
'''
SHOW_FLAT = '''
sales = at_least(sales_by_product(orders), args.min)
if args.total:
    print(sum(sales.values()))
else:
    for product, won in sales.items():
        print(product, won)
'''


def _in(text):
    """main() 안으로 넣으려고 네 칸 들여 써요."""
    return "".join("    " + t if t.strip() else t for t in text.splitlines(True))


PARSER = _in(P_NEW + P_FILE + P_MIN + P_TOTAL + P_ARGS)
SHOW = _in(SHOW_FLAT[1:])

GUARD = '''if __name__ == "__main__":
    main()
'''

OPEN_ARGS = '''    with open(args.file, encoding="utf-8") as f:
        orders = read_orders(f)
'''
OPEN_STDIN = '''    if args.file == "-":
        orders = read_orders(sys.stdin)
    else:
        with open(args.file, encoding="utf-8") as f:
            orders = read_orders(f)
'''
OPEN_BAD = OPEN_STDIN.replace("orders = ", "orders, bad = ")
BAD_OUT = '''    for line in bad:
        print("건너뜀:", line)
'''
BAD_ERR = '''    for line in bad:
        print("건너뜀:", line, file=sys.stderr)
'''
OPEN_RETURN = '''    if args.file == "-":
        orders, bad = read_orders(sys.stdin)
    elif os.path.exists(args.file):
        with open(args.file, encoding="utf-8") as f:
            orders, bad = read_orders(f)
    else:
        print("파일이 없어요:", args.file, file=sys.stderr)
        return
'''
OPEN_EXIT = OPEN_RETURN.replace("        return\n", "        sys.exit(1)\n")

HELP_STDIN = 'help="주문 파일 이름. -를 적으면 파이프로 받아요"'
PARSER_STDIN = PARSER.replace('help="주문 파일 이름"', HELP_STDIN)
PARSER_ENV = PARSER_STDIN.replace("default=0, help=", 'default=os.environ.get("REPORT_MIN", "0"),\n                        help=')


def _join(*blocks):
    return "\n\n".join(b for b in blocks)


def _main(parser, body, bad=""):
    return "def main():\n" + parser + "\n" + body + "\n" + (bad + "\n" if bad else "") + SHOW


STAGES = {
    "hard": _join(READ_1, SALES, TAIL_1),
    "argv": _join("import sys\n", READ_1, SALES, TAIL_1.replace('"mon.txt"', "sys.argv[1]")),
    "file": _join("import argparse\n", READ_1, SALES, P_NEW + P_FILE + P_ARGS + OPEN_FLAT + SHOW_ALL),
    "min": _join("import argparse\n", READ_1, SALES, LEAST, P_NEW + P_FILE + P_MIN + P_ARGS + OPEN_FLAT + SHOW_MIN),
    "total": _join("import argparse\n", READ_1, SALES, LEAST, P_NEW + P_FILE + P_MIN + P_TOTAL + P_ARGS + OPEN_FLAT + SHOW_FLAT),
    "main": _join("import argparse\n", READ_1, SALES, LEAST, _main(PARSER, OPEN_ARGS), GUARD),
    "stdin": _join("import argparse\nimport sys\n", READ_1, SALES, LEAST, _main(PARSER_STDIN, OPEN_STDIN), GUARD),
    "badout": _join("import argparse\nimport sys\n", READ_2, SALES, LEAST, _main(PARSER_STDIN, OPEN_BAD, BAD_OUT), GUARD),
    "stderr": _join("import argparse\nimport sys\n", READ_2, SALES, LEAST, _main(PARSER_STDIN, OPEN_BAD, BAD_ERR), GUARD),
    "return": _join("import argparse\nimport os\nimport sys\n", READ_2, SALES, LEAST, _main(PARSER_STDIN, OPEN_RETURN, BAD_ERR), GUARD),
    "exit": _join("import argparse\nimport os\nimport sys\n", READ_2, SALES, LEAST, _main(PARSER_STDIN, OPEN_EXIT, BAD_ERR), GUARD),
    "env": _join("import argparse\nimport os\nimport sys\n", READ_2, SALES, LEAST, _main(PARSER_ENV, OPEN_EXIT, BAD_ERR), GUARD),
}

BARS = '''import sys

for line in sys.stdin:
    product, won = line.split()
    print("#" * (int(won) // 1000), product)
'''

KEY_CHECK = '''import os
import sys

key = os.environ.get("SHOP_API_KEY")
if not key:
    print("SHOP_API_KEY가 없어요", file=sys.stderr)
    sys.exit(1)
print("SHOP_API_KEY가 있어요")
'''

TRY_MIN = '''from report import at_least

print(at_least({"볼펜": 5000, "필통": 5500}, 5500))
'''

if __name__ == "__main__":
    import sys
    print(STAGES[sys.argv[1]], end="")
