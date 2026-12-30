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
print("=== 1. 만들고 조회하기")
run(['student = ["kim", 90, 85, 77]\nprint(student[2])',
     'student = {"name": "kim", "kor": 90,\n           "eng": 85, "math": 77}\nprint(student["eng"])',
     PRICES + '\nprint(prices)\nprint(type(prices))\nprint(len(prices))\ncart = {}\nprint(cart)\nprint(len(cart))',
     'print(prices["pen"])\nprice = prices["stamp"]\nprint(price * 2)',
     'prices["scissors"]',
     'print(prices.get("pen"))\nprint(prices.get("scissors"))\nprint(prices.get("scissors", 0))',
     'print(prices["stampp"] if "stampp" in prices else 5000)\nprint(prices.get("stampp", 5000))\nprint(prices["stamp"] if "stamp" in prices else 5000)\nprint(prices.get("stamp", 5000))',
     'sale = {"stamp": None}\nprint(sale.get("stamp", 5000))\nprint(sale.get("stampp", 5000))'])
print("=== 2. 바꾸고 지우기")
run([PRICES + '\nprices["scissors"] = 4000\nprint(prices)\nprices["pen"] = 5500\nprint(prices)\nprint(len(prices))',
     'dup = {"pen": 5000, "pen": 5500}\nprint(dup)\nprint(len(dup))\nscore = {"kim": 90, "lee": 90, "park": 90}\nprint(score)',
     'del prices["scissors"]\nprint(prices)\nprice = prices.pop("stamp")\nprint(price)\nprint(prices)',
     'del prices["scissors"]',
     'print("pen" in prices)\nprint("scissors" in prices)\nprint("scissors" not in prices)\nprint(5500 in prices)\nprint(len(prices))'])
print("=== 3. 모든 항목 다루기")
run([PRICES + '\nprint(prices.keys())\nprint(prices.values())\nprint(prices.items())\nprint(list(prices.keys()))',
     'keys = list(prices.keys())\nprint(keys)\nprint(keys[0])\nprint(list(prices.values())[-1])\npair = list(prices.items())[1]\nprint(pair)\nprint(pair[0], pair[1])',
     'prices.keys()[0]',
     'for name in prices:\n    print(name)',
     'for name, price in prices.items():\n    print(f"{name:<8}{price:>6,}원")',
     'print(sum(prices.values()))\nprint(max(prices.values()))\nprint(5000 in prices.values())\ncart = {"stamp": 3, "note": 2}\nprint(sorted(cart))',
     'settings = {"name": "kim"}\nprint(settings.get("name", "guest"))\nprint(settings.get("lang", "ko"))\nprint(settings.get("theme", "light"))\nprint(settings)',
     'cart = {"note": 2, "scissors": 1}\ntotal = 0\nfor name, qty in cart.items():\n    price = prices.get(name, 0)\n    print(name, name in prices, price * qty)\n    total += price * qty\nprint("합계:", total)',
     'words = "note pen note stamp note pen".split()\ncount = {}\nfor w in words:\n    count[w] = count.get(w, 0) + 1\nprint(count)\nprint(count["note"])',
     'votes = {}\nvotes["note"] = votes["note"] + 1'])
SOLD = ('orders = [{"product": "note", "qty": 2},\n          {"product": "pen", "qty": 1},\n          {"product": "note", "qty": 1},\n'
        '          {"product": "stamp", "qty": 2},\n          {"product": "pen", "qty": 3}]\nsold = {}\nfor order in orders:\n    name = order["product"]\n'
        '    sold[name] = sold.get(name, 0) + order["qty"]\nprint(sold)\nprint(sold["pen"])\nprint(sum(sold.values()))')
print("=== 4. 리스트와 함께 쓰기, 5. 실제로 써 보기 (한 커널)")
run(['scores = {"kim": [90, 85, 77],\n          "lee": [70, 95, 88],\n          "park": [60, 75, 99]}\nprint(scores["lee"])\nprint(scores["lee"][1])\nfor name, s in scores.items():\n    print(name, sum(s), max(s))',
     'orders = [{"product": "note", "price": 4500, "qty": 2},\n          {"product": "pen", "price": 5000, "qty": 1},\n          {"product": "stamp", "price": 6500, "qty": 3}]\nprint(len(orders))\nprint(orders[1])\nprint(orders[1]["product"])\nprint(orders[2]["price"] * orders[2]["qty"])',
     'for order in orders:\n    print(order["product"], order["price"] * order["qty"])',
     'scores[0]', 'scores["Lee"]', 'orders["product"]',
     'print("=" * 33)\nprint(f"{\'우리 문구\':^29}")\nprint(f"{\'2026-11-03  14:30\':^33}")\nprint("=" * 33)\nprint(f"{\'상품명\':<7}{\'단가\':>6}{\'수량\':>3}{\'금액\':>8}")\nprint("-" * 33)\ntotal = 0\ncount = 0\nfor order in orders:\n    amount = order["price"] * order["qty"]\n    print(f"{order[\'product\']:<10}{order[\'price\']:>8,}{order[\'qty\']:>5}{amount:>10,}")\n    total += amount\n    count += order["qty"]\nprint("-" * 33)\nprint(f"{\'수량\':<6}{count:>15}")\nprint(f"{\'합계\':<6}{total:>25,}")\nprint("=" * 33)\nprint(f"{\'감사합니다\':^28}")',
     PRICES + '\ncart = {"note": 2, "stamp": 3}\ntotal = 0\nfor name, qty in cart.items():\n    price = prices[name]\n    print(f"{name} {qty}개 {price * qty:,}원")\n    total += price * qty\nprint(f"합계 {total:,}원")',
     SOLD])
print("=== 6. 직접 해 보기에만 있는 셀")
run([PRICES + '\nfor name, price in prices:\n    print(name, price)'])
# 고쳐 보는 셀: 첫 셀이 처음 코드, 둘째 셀이 고친 답. practice.json의 expect는 고친 답의 출력이에요.
AGAIN = ('orders = [{"product": "note", "qty": 2},\n          {"product": "pen", "qty": 1},\n          {"product": "note", "qty": 3}]\n'
         'sold = {}\nfor order in orders:\n    name = order["product"]\n    sold[name] = ')
run([AGAIN + 'order["qty"]\nprint(sold)', AGAIN + 'sold.get(name, 0) + order["qty"]\nprint(sold)'])
