"""Runs the notebook cells shown in the deck with the project's own kernel and prints each output.
Used by tools/demo.sh. Each run() is one fresh kernel, like opening the notebook and pressing Run All."""
import nbclient
import nbformat


def run(cells):
    nb = nbformat.v4.new_notebook()
    nb.cells = [nbformat.v4.new_code_cell(c) for c in cells]
    nbclient.NotebookClient(nb, kernel_name="python3", allow_errors=True).execute()
    for c in nb.cells:
        print(f"--- [{c.execution_count}] {c.source!r}")
        for o in c.outputs:
            if o.output_type == "error":
                print(f"{o.ename}: {o.evalue}")
            else:
                print(o.get("text") or o.get("data", {}).get("text/plain"))


PRICES = 'prices = {"note": 4500, "pen": 5000, "stamp": 6500}'
BUY = 'if money >= price:\n    print("주문할 수 있어요")\nprint("다음 고객")'
SALE = 'if total >= 20000:\n    print("10% 할인")\nelif total >= 10000:\n    print("5% 할인")\nelse:\n    print("할인 없음")'

print("=== 1. 왜 필요한가와 참, 거짓")
run([PRICES + '\norder = "tape"\nprint(prices[order])',
     'money = 5000\nprice = 4500\n' + BUY,
     'print(money >= price)\nprint(money == price)\nprint("tape" in prices)\nprint("tape" not in prices)\nprint(type(money >= price))'])

print("=== 2. if, else, elif")
run(['price = 4500\nmoney = 5000\n' + BUY,
     'money = 3000\n' + BUY,
     'money = 3000\nif money >= price:\n    print("주문할 수 있어요")\n    print("상품을 보냈어요")\nprint("다음 고객")',
     'money = 3000\nif money >= price:\n    print("주문할 수 있어요")\nprint("상품을 보냈어요")\nprint("다음 고객")',
     'money = 3000\nif money >= price:\n    print("주문할 수 있어요")\nelse:\n    print(f"{price - money}원 더 필요해요")',
     'total = 12000\n' + SALE,
     'total = 25000\n' + SALE,
     'total = 3000\n' + SALE,
     'total = 25000\nif total >= 10000:\n    print("5% 할인")\nelif total >= 20000:\n    print("10% 할인")\nelse:\n    print("할인 없음")',
     'total = 25000\nif total >= 20000:\n    print("10% 할인")\nif total >= 10000:\n    print("5% 할인")'])

print("=== 3. 조건 합치기")
run(['height = 130\nage = 9\nif height >= 120 and age >= 7:\n    print("탈 수 있어요")\nelse:\n    print("다음에 타요")',
     'height = 110\nif height >= 120 and age >= 7:\n    print("탈 수 있어요")\nelse:\n    print("다음에 타요")',
     'height = 130\nif height >= 120:\n    if age >= 7:\n        print("탈 수 있어요")',
     'is_member = False\ntotal = 60000\nif is_member or total >= 50000:\n    print("배송비가 무료예요")',
     PRICES + '\norder = "tape"\nif not order in prices:\n    print("가격표에 없어요")\nif order not in prices:\n    print("가격표에 없어요")',
     'hour = 14\nif 9 <= hour < 18:\n    print("상담할 수 있어요")\nif hour >= 9 and hour < 18:\n    print("상담할 수 있어요")',
     'hour = 20\nif 9 <= hour < 18:\n    print("상담할 수 있어요")\nelse:\n    print("상담 시간이 끝났어요")',
     'print(bool(0), bool(4500))\nprint(bool(""), bool("pen"))\nprint(bool([]), bool(["pen"]))\nprint(bool({}), bool(set()))\nprint(bool(None))',
     'orders = []\nif orders:\n    print(len(orders), "개 주문")\nelse:\n    print("아직 주문이 없어요")\nif len(orders) > 0:\n    print(len(orders), "개 주문")\nelse:\n    print("아직 주문이 없어요")'])

print("=== 4. for와 함께, 줄여 쓰기")
run([PRICES + '\nprice_list = [4500, 5000, 6500, 4000]\ncheap = []\nfor p in price_list:\n    if p <= 5000:\n        cheap.append(p)\nprint(cheap)',
     'orders = ["note", "pen", "note", "stamp", "scissors", "note"]\nn = 0\nfor o in orders:\n    if o == "note":\n        n += 1\nprint(n)\nprint(orders.count("note"))',
     'for name, price in prices.items():\n    if price <= 5000:\n        print(name, price)',
     'total = 12000\nif total >= 10000:\n    msg = "5% 할인"\nelse:\n    msg = "할인 없음"\nprint(msg)\nmsg = "5% 할인" if total >= 10000 else "할인 없음"\nprint(msg)',
     'if "stampp" in prices:\n    price = prices["stampp"]\nelse:\n    price = 5000\nprint(price)\nprint(prices["stampp"] if "stampp" in prices else 5000)\nprint(prices.get("stampp", 5000))',
     'products = {"note", "stamp"}\nif "tape" in products:\n    products.remove("tape")\nprint(sorted(products))\nproducts.discard("tape")\nprint(sorted(products))',
     'orders = ["pen", "note", "pen",\n          "stamp", "note"]\nkinds = []\nfor o in orders:\n    if o not in kinds:\n        kinds.append(o)\nprint(kinds)\nprint(sorted(set(orders)))'])

print("=== 5. 자주 나는 오류")
run(['order = "pen"\nif order = "pen":\n    print("볼펜이에요")',
     'if order == "pen"\n    print("볼펜이에요")',
     'if order == "pen":\nprint("볼펜이에요")',
     'if order == "pen":\n    print("볼펜이에요")\n      print("5,000원이에요")',
     'order = "stamp"\nif order == "note" or "pen":\n    print("할인 상품이에요")\nprint(order == "note" or "pen")',
     'if order == "note" or order == "pen":\n    print("할인 상품이에요")\nelse:\n    print("할인 상품이 아니에요")\nprint(order in ["note", "pen"])',
     'price = "4500"\nif price >= 4000:\n    print("4000원 넘어요")',
     'if int(price) >= 4000:\n    print("4000원 넘어요")'])

print("=== 6. 실습")
run([PRICES + '\ncart = {"note": 2, "stamp": 1}\ntotal = 0\nfor name, qty in cart.items():\n    total += prices[name] * qty\nif total >= 20000:\n    rate = 10\nelif total >= 10000:\n    rate = 5\nelse:\n    rate = 0\nsale = total * rate // 100\nprint(f"합계 {total:>7,}원")\nprint(f"할인 {sale:>7,}원 ({rate}%)")\nprint(f"결제 {total - sale:>7,}원")',
     'scores = [["kim", 92], ["lee", 78], ["park", 85], ["choi", 59]]\nfor name, score in scores:\n    if score >= 90:\n        grade = "A"\n    elif score >= 80:\n        grade = "B"\n    elif score >= 70:\n        grade = "C"\n    else:\n        grade = "F"\n    print(f"{name:<5}{score:>3}  {grade}")',
     'orders = ["note", "scissors", "stamp", "note", "tape"]\ntotal = 0\nskipped = []\nfor o in orders:\n    if o in prices:\n        print(f"{o:<8}{prices[o]:>6,}원")\n        total += prices[o]\n    else:\n        skipped.append(o)\nprint(f"합계 {total:,}원")\nif skipped:\n    print("없는 상품:", skipped)'])
