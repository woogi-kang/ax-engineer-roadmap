"""Runs the notebook cells shown in the deck with the project's own kernel and prints each output.
Used by tools/demo.sh. Each run() is one fresh kernel, like opening the notebook and pressing Run All.
Error lines keep only the last line of the traceback. Function objects print with a memory address that changes on every run."""
import nbclient
import nbformat


def run(cells, timeout=None):
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_code_cell(c) for c in cells]
    kw = dict(timeout=timeout, interrupt_on_timeout=True) if timeout else {}
    nbclient.NotebookClient(nb, kernel_name="python3", allow_errors=True, **kw).execute()
    for c in nb.cells:
        print(f"--- [{c.execution_count}] {c.source!r}")
        for o in c.outputs:
            if o.output_type == "error":
                print(f"{o.ename}: {o.evalue}")
            else:
                t = o.get("text") or o.get("data", {}).get("text/plain")
                lines = t.splitlines()
                if len(lines) > 12:
                    t = "\n".join(lines[:5]) + f"\n... ({len(lines)} lines)"
                print(t)




PRICES = 'prices = {"note": 4500, "pen": 5000, "stamp": 6500}'

print("=== 1. 왜 필요한가")
run([PRICES + '\ncart = ["note", "stamp"]\ntotal = 0\nfor name in cart:\n    total += prices[name]\nprint(f"합계 {total:,}원")\ncart = ["pen", "pen", "stamp"]\ntotal = 0\nfor name in cart:\n    total += prices[name]\nprint(f"합계 {total:,}원")',
     'cart = ["note", "stamp"]\nprint(len(cart))\nprint(sorted([6500, 4500, 5000]))\nprint(sum([4500, 6500]))',
     'def hello():\n    print("어서 오세요")\n\nhello()\nhello()'])

print("=== 2. 정의와 호출")
run(['def hello():\n    print("어서 오세요")\n    print("우리 문구예요")',
     'hello()',
     'print("첫 번째 고객")\nhello()\nprint("다음 고객")\nhello()'])

print("=== 3. 매개변수와 인자")
run(['def greet(name):\n    print(f"{name}님, 어서 오세요")\n\ngreet("kim")\ngreet("lee")',
     'def order(product_name, qty):\n    print(f"{product_name} {qty}개 주문 받았어요")\n\norder("pen", 2)\norder("note", 1)',
     'order(2, "pen")'])

print("=== 4. return")
run(['def price_of(qty):\n    return 4500 * qty\n\nx = price_of(2)\nprint(x)\nprint(price_of(3) + 1000)',
     'def show(qty):\n    print(4500 * qty)\n\na = show(2)\nprint("a:", a)',
     'def calc(qty):\n    return 4500 * qty\n\nb = calc(2)\nprint("b:", b)\nprint(b + 1000)',
     'result = print("안녕")\nprint(result)\nprint(type(result))',
     'def hi():\n    print("안녕")\nprint(hi())',
     'def check(stock):\n    if stock == 0:\n        return "품절"\n    return "주문 가능"\n\nprint(check(0))\nprint(check(3))',
     'def summary(prices):\n    return sum(prices), len(prices)\n\nprint(summary([4500, 5000, 6500]))\ntotal, n = summary([4500, 5000, 6500])\nprint(total, n)'])

print("=== 5. 오류와 함정")
run(['def hello():\n    print("어서 오세요")\n\nhello',
     'print(hello)',
     'def order(product_name, qty):\n    print(f"{product_name} {qty}개 주문 받았어요")\n\norder("pen")',
     'order("pen", 2, "red")',
     'def calc(qty):\n    total = 4500 * qty\n    return total\n    print("계산 끝")\n\nprint(calc(2))',
     'def show(qty):\n    print(4500 * qty)\n\nshow(2) + 1000'])
run(['welcome()\n\ndef welcome():\n    print("어서 오세요")',
     'welcome()'])

print("=== 6. 실습")
run([PRICES + '\n\ndef calc_total(cart, prices):\n    total = 0\n    for name in cart:\n        total += prices[name]\n    return total\n\ncart1 = ["note", "stamp"]\ncart2 = ["pen", "pen", "stamp"]\nprint(f"합계 {calc_total(cart1, prices):,}원")\nprint(f"합계 {calc_total(cart2, prices):,}원")',
     'def can_order(stock, name):\n    if stock[name] > 0:\n        return True\n    return False\n\nstock = {"note": 3, "pen": 0, "stamp": 2}\nfor o in ["note", "pen", "stamp"]:\n    if can_order(stock, o):\n        print(o, "주문 받았어요")\n    else:\n        print(o, "품절이에요")',
     'def grade(score):\n    if score >= 90:\n        return "A"\n    elif score >= 80:\n        return "B"\n    elif score >= 70:\n        return "C"\n    return "F"\n\nscores = [["kim", 92], ["lee", 78], ["park", 85], ["choi", 59]]\nfor name, score in scores:\n    print(f"{name:<5}{score:>3}  {grade(score)}")',
     'def discount_rate(total):\n    if total >= 20000:\n        return 10\n    elif total >= 10000:\n        return 5\n    return 0\n\ndef pay(total):\n    rate = discount_rate(total)\n    sale = total * rate // 100\n    return total - sale\n\nprint(pay(8000))\nprint(pay(15500))\nprint(pay(22000))'])
