"""Runs the notebook cells shown in the deck with the project's own kernel and prints each output.
Used by tools/demo.sh. Each run() is one fresh kernel, like opening the notebook and pressing Run All.
A set of strings prints in a different order on every new kernel. run() fixes PYTHONHASHSEED per kernel
so the deck can be regenerated with the same output; students will often see another order."""
import os
import nbclient
import nbformat


def run(cells, seed=0):
    os.environ["PYTHONHASHSEED"] = str(seed)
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


PRODUCTS = 'products = {"pen", "note", "stamp"}'
ORDERS = 'orders = ["pen", "note", "pen", "stamp", "note"]'
print("=== 1. 집합이 뭔가요")
run([ORDERS + '\nprint(orders)\nprint(len(orders))',
     'nums = [3, 1, 3, 2, 1]\nprint(nums)\nprint(set(nums))',
     'nums = {3, 1, 2, 3}\nprint(nums)\nprint(type(nums))\nprint(len(nums))',
     PRODUCTS + '\nprint(products)\nprint(sorted(products))',
     'kinds = set(orders)\nprint(kinds)\nprint(len(orders), len(kinds))\nprint(sorted(kinds))',
     'kinds = set()\nfor o in orders:\n    kinds.add(o)\nprint(sorted(kinds))',
     'a = {}\nprint(type(a))\nb = set()\nprint(type(b))\nprint(b)\nprint(len(b))',
     'cart = {}\ncart.add("note")',
     'ok = {1, "kim", (2, 3)}\nprint(len(ok))',
     'bad = {[1, 2], 3}',
     'd = {[1, 2]: "a"}'], seed=30)
print("=== 1b. 같은 셀을 새 커널에서")
run([PRODUCTS + '\nprint(products)\nprint(sorted(products))'], seed=13)
print("=== 2. 바꾸고 확인하기")
run([PRODUCTS + '\nproducts.add("scissors")\nprint(products)\nproducts.add("note")\nprint(products)\nprint(len(products))',
     'products.remove("pen")\nprint(products)',
     'products.remove("tape")',
     'products.discard("tape")\nproducts.discard("scissors")\nprint(products)',
     'products.update(["tape", "scissors", "note"])\nprint(products)\nprint(len(products))',
     'one = products.pop()\nprint(one)\nprint(products)\nnums = [10, 20, 30]\nprint(nums.pop())',
     'products.clear()\nprint(products)\nprint(len(products))',
     PRODUCTS + '\nprint("pen" in products)\nprint("scissors" in products)\nprint("scissors" not in products)',
     'products[0]',
     'print(sorted(products))\nprint(sorted(products)[0])\nprint(list(products))',
     'products.sort()',
     'nums = {30, 10, 20}\nprint(sorted(nums))\nprint(sorted(nums, reverse=True))\nprint(sorted(products, reverse=True))\nprint(type(sorted(products)))\nprint(products)',
     'orders = ["tape", "stamp", "tape",\n          "note", "stamp"]\nprint(sorted(set(orders)))',
     'for name in products:\n    print(name)',
     'for name in sorted(products):\n    print(name)'], seed=30)
print("=== 3. 집합 연산")
run(['a = {1, 2, 3, 4}\nb = {3, 4, 5, 6}\nprint(a | b)\nprint(a.union(b))',
     'print(a & b)\nprint(a.intersection(b))',
     'print(a - b)\nprint(b - a)\nprint(a.difference(b))',
     'c = a | b\nprint(a, b)\nprint(len(c), len(a & b))',
     'c = set(a)\nfor x in b:\n    c.add(x)\nprint(c)'], seed=30)
print("=== 4. 비교와 오류")
run(['print(set("banana"))\nprint(len(set("banana")))\nprint(set(["banana"]))\nprint({"banana"})'], seed=30)
print("=== 5. 실습")
run(['orders = ["note", "pen", "note", "stamp",\n          "note", "pen", "scissors"]\nkinds = set(orders)\nprint(f"주문 {len(orders)}개, 상품 {len(kinds)}가지")\nfor name in sorted(kinds):\n    print(name, orders.count(name))',
     'python_class = {"kim", "lee", "park", "choi"}\ndata_class = {"park", "choi", "jung", "kang"}\nboth = python_class & data_class\nprint(sorted(both))\nprint(sorted(python_class - data_class))\nprint(sorted(data_class - python_class))\nprint(f"모두 {len(python_class | data_class)}명")',
     'prices = {"note": 4500, "pen": 5000, "stamp": 6500}\norders = ["note", "scissors", "stamp", "tape", "note"]\nprint(set(prices))\nprint(sorted(set(orders) - set(prices)))\nprint(sorted(set(orders) & set(prices)))',
     'total = 0\nfor name in sorted(set(orders) & set(prices)):\n    qty = orders.count(name)\n    print(f"{name:<8}{qty}개 {prices[name] * qty:>7,}원")\n    total += prices[name] * qty\nprint(f"합계 {total:,}원")'], seed=30)
print("=== 참고 (if, 읽기만)")
run(['orders = ["pen", "note", "pen", "stamp", "note"]\nkinds = []\nfor o in orders:\n    if o not in kinds:\n        kinds.append(o)\nprint(kinds)',
     'a = {1, 2, 3, 4}\nb = {3, 4, 5, 6}\nboth = set()\nfor x in a:\n    if x in b:\n        both.add(x)\nprint(both)',
     'only_a = set()\nfor x in a:\n    if x not in b:\n        only_a.add(x)\nprint(only_a)',
     'products = {"note", "stamp"}\nif "tape" in products:\n    products.remove("tape")\nprint(sorted(products))'], seed=30)
