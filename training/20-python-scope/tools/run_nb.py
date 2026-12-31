"""Runs the notebook cells shown in the deck with the project's own kernel and prints each output.
Used by tools/demo.sh. Each run() is one fresh kernel, like opening the notebook and pressing Run All.
Error lines keep only the last line of the traceback."""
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




print("=== 1. 왜 필요한가")
run(['def order(product_name, size):\n    print(f"{product_name} {size} 사이즈")\n\norder("note", "A5")\norder("file", "A5")\norder("memo", "A5")',
     'order("note")',
     'def calc():\n    total = 4500 * 2\n\ncalc()\nprint(total)',
     'def order(product_name, size="A5"):\n    print(f"{product_name} {size} 사이즈")\n\norder("note")\norder("note", "A4")'])

print("=== 2. 기본값과 키워드 인자")
run(['def order(product_name, size="A5", qty=1):\n    print(f"{product_name} {size} {qty}개")\n\norder("note")\norder("note", "A4")\norder("note", "A4", 2)\norder("note", qty=3)',
     'order(size="A4", product_name="memo")\norder("memo", qty=2, size="A6")',
     'def order(size="A5", product_name):\n    print(product_name, size)',
     'order(size="A4", "memo")',
     'print("note", "pen", sep=" / ")\nprint("note", end=" ")\nprint("pen")\nprint(sorted([5000, 4500, 6500], reverse=True))'])

print("=== 3. 지역 변수")
run(['def calc():\n    total = 4500 * 2\n    print("안:", total)\n\ncalc()\nprint("밖:", total)',
     'def greet(name):\n    print(f"{name}님, 어서 오세요")\n\ngreet("kim")\nprint(name)',
     'def add_order():\n    count = 0\n    count += 1\n    print("주문", count)\n\nadd_order()\nadd_order()\nadd_order()'])

print("=== 4. 전역 변수")
run(['shop = "우리 문구"\n\ndef hello():\n    print(f"{shop}에 어서 오세요")\n\nhello()',
     'price = 4500\n\ndef set_price():\n    price = 5000\n    print("안:", price)\n\nset_price()\nprint("밖:", price)',
     'count = 0\n\ndef visit():\n    count = count + 1\n\nvisit()',
     'count = 0\n\ndef visit():\n    global count\n    count = count + 1\n\nvisit()\nvisit()\nvisit()\nprint(count)',
     'def visit(count):\n    return count + 1\n\ncount = 0\ncount = visit(count)\ncount = visit(count)\ncount = visit(count)\nprint(count)'])

print("=== 5. 리스트와 딕셔너리 넘기기")
run(['def add_item(cart, name):\n    cart.append(name)\n\nmy_cart = ["note"]\nadd_item(my_cart, "stamp")\nadd_item(my_cart, "pen")\nprint(my_cart)',
     'def add_one(n):\n    n += 1\n    print("안:", n)\n\nx = 1\nadd_one(x)\nprint("밖:", x)',
     'def sell(stock, name):\n    stock[name] -= 1\n\nstock = {"note": 3, "pen": 1}\nsell(stock, "pen")\nsell(stock, "note")\nprint(stock)',
     'def with_item(cart, name):\n    new_cart = cart.copy()\n    new_cart.append(name)\n    return new_cart\n\nmy_cart = ["note"]\nbig_cart = with_item(my_cart, "stamp")\nprint(my_cart)\nprint(big_cart)'])

print("=== 6. 실습")
run(['def take_order(stock, name, qty=1):\n    if stock[name] < qty:\n        print(f"{name} {qty}개: 재고가 {stock[name]}개뿐이에요")\n        return False\n    stock[name] -= qty\n    print(f"{name} {qty}개 주문 완료")\n    return True\n\nstock = {"note": 3, "pen": 1, "stamp": 2}\ntake_order(stock, "note", 2)\ntake_order(stock, "pen")\ntake_order(stock, "pen")\ntake_order(stock, "stamp", qty=3)\nprint(stock)',
     'prices = {"note": 4500, "pen": 5000, "stamp": 6500}\n\ndef calc_total(cart, prices):\n    total = 0\n    for name, qty in cart.items():\n        total += prices[name] * qty\n    return total\n\ndef print_order(cart, prices, rate=0):\n    total = calc_total(cart, prices)\n    sale = total * rate // 100\n    for name, qty in cart.items():\n        print(f"{name:<7}{qty}개 {prices[name] * qty:>7,}원")\n    print(f"할인   {rate:>2}% {sale:>7,}원")\n    print(f"결제       {total - sale:>7,}원")',
     'cart1 = {"note": 2, "stamp": 1}\ncart2 = {"pen": 3, "stamp": 2}\nprint_order(cart1, prices)\nprint("---")\nprint_order(cart2, prices, rate=10)',
     'def add_point(points, name, amount, rate=5):\n    points[name] = points.get(name, 0) + amount * rate // 100\n\npoints = {"kim": 300}\nadd_point(points, "kim", 9000)\nadd_point(points, "lee", 6500)\nadd_point(points, "lee", 10000, rate=10)\nprint(points)'])

print("=== 7. 실습 칸에만 있는 셀 (하나씩 새 커널)")
ORDER = 'def order(product_name, size="A5", qty=1):\n    print(f"{product_name} {size} {qty}개")\n\n'
run([ORDER + 'order("note", siz="A4")'])
run([ORDER + 'order("note", product_name="memo")'])
run(['total = 100\n\ndef calc():\n    total = 4500 * 2\n    print("안:", total)\n\ncalc()\nprint("밖:", total)'])
run(['def add_stamp(cart):\n    cart += ["stamp"]\n\ndef change_cart(cart):\n    cart = ["scissors"]\n\nmy_cart = ["note"]\nadd_stamp(my_cart)\nchange_cart(my_cart)\nprint(my_cart)'])
# 고쳐 보는 칸: 첫 셀이 처음 코드, 둘째 셀이 고친 답. practice.json의 expect는 고친 답의 출력이에요.
CALC = 'def calc():\n    total = 4500 * 2\n'
run([CALC + '\ncalc()\nprint("밖:", total)'])
run([CALC + '    return total\n\ntotal = calc()\nprint("밖:", total)'])

print("=== 8. README의 실무 상황 (바깥 total을 바꾸는 함수와 고친 함수)")
SHOW = 'print(order_total([4500, 6500]))\nprint(order_total([5000]))'
run(['total = 0\n\ndef order_total(prices):\n    global total\n    for price in prices:\n        total += price\n    return total\n\n' + SHOW])
run(['def order_total(prices):\n    total = 0\n    for price in prices:\n        total += price\n    return total\n\n' + SHOW])
