"""Every notebook cell shown in the deck, in slide order. One list per part: each part runs in a fresh kernel.
tools/run_nb.py runs them with the hello-uv kernel and writes tools/outputs.json; tools/gen.py reads both."""

ORDERS = 'orders = [("note", 4500, 2), ("pen", 5000, 1), ("stamp", 6500, 3)]'

PARTS = {
    # 들어가기: 1강에서 배운 것만으로 주문 세 건을 출력해요.
    "intro": [
        ("why", 'print("note", 4500, 2, 4500 * 2)\nprint("pen", 5000, 1, 5000 * 1)\nprint("stamp", 6500, 3, 6500 * 3)\nprint("합계", 4500 * 2 + 5000 * 1 + 6500 * 3)'),
    ],
    "strings": [
        ("str-make", 'a = \'kim\'\nb = "kim"\nprint(a == b)\nprint(len("hello"))\nprint("It\'s me")'),
        ("str-index", 'word = "python"\nprint(word[0])\nprint(word[1])\nprint(word[-1])'),
        ("str-index-err", 'word[6]'),
        ("str-slice", 'print(word[0:2])\nprint(word[2:5])\nprint(word[:2])\nprint(word[2:])'),
        ("print-sep", 'print("kim", "lee")\nprint("kim", "lee", sep="-")\nprint("2026", "11", "02", sep=".")\nprint("hello", end=" ")\nprint("world")\nprint("첫째 줄\\n둘째 줄")\nprint("이름\\tkim")'),
        ("fmt-ways", 'product = "볼펜"\nprice = 5000\nqty = 2\nprint("주문: %s %d개" % (product, qty))\nprint("주문: {} {}개".format(product, qty))\nprint(f"주문: {product} {qty}개")'),
        ("fmt-sd", 'print("%s %d개" % (product, qty))\nprint(f"{product} {qty}개")\nprint(f"{product} {qty + 1}개")'),
        ("fmt-format", 'print("{0} {1}원 {2}개".format(product, price, qty))\nprint("{0} {2}개, 하나에 {1}원".format(product, price, qty))\nprint("{0}, {0}".format(product))'),
        ("fmt-width", 'print("[%5d]" % 42)\nprint(f"[{42:5d}]")\nprint(f"[{42:<5d}]")\nprint(f"[{42:05d}]")\nprint(f"[{\'kim\':5}]")\nprint(f"[{\'kim\':>5}]")'),
        ("fmt-float", 'pi = 3.141592\nprint("%.2f" % pi)\nprint(f"{pi:.2f}")\nprint(f"{pi:.4f}")\nprint(f"[{pi:8.2f}]")'),
        ("fmt-comma", 'price = 1234567\nprint(f"{price:,}원")\nprint(f"{1234567.891:,.2f}")\nfee = 35000\nprint(f"[{fee:8,}]")\nprint(f"{product} {qty}개, 합계 {5000 * qty:,}원")'),
        ("fmt-align", 'print(f"{\'kim\':<6}{90:>5}")\nprint(f"{\'lee\':<6}{100:>5}")\nprint(f"{\'park\':<6}{7:>5}")\nprint("%-6s%5d" % ("park", 7))'),
        ("fmt-compare", 'print("[{0:5d}]".format(42))\nprint("{0:.2f}".format(pi))\nprint("{0:,}원".format(price))'),
        ("fmt-err1", '"%d개" % "kim"'),
        ("fmt-err2", '"%s %d개" % product'),
        ("fmt-err3", 'f"{product:d}"'),
        ("fmt-err4", '"%,d" % price'),
    ],
    "lists": [
        ("list-make", 'prices = [4500, 5000, 6500]\nprint(prices)\nprint(len(prices))\nprint(type(prices))'),
        ("list-index", 'products = ["note", "pen", "stamp"]\nprint(products[0])\nprint(products[-1])\nprint(products[0:2])'),
        ("list-change", 'prices[0] = 4800\nprices.append(3000)\nprint(prices)\nprint(sum(prices))\nprint(max(prices))\nprint(min(prices))'),
        ("list-methods", 'cart = ["note", "pen"]\ncart.append("stamp")\ncart.insert(0, "scissors")\ncart.remove("pen")\nlast = cart.pop()\nfirst = cart.pop(0)\nprint(cart, last, first)'),
        ("list-find", 'scores = [70, 95, 80, 95]\nprint(scores.count(95))\nprint(scores.index(80))\nprint(95 in scores)\nscores.sort()\nprint(scores)\nscores.sort(reverse=True)\nprint(scores)'),
        ("list-slice", 'nums = [10, 20, 30, 40, 50, 60]\nprint(nums[1:4])\nprint(nums[:3])\nprint(nums[-2:])\nprint(nums[::2])\nprint(nums[::-1])'),
        ("list-nested", 'table = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]\nprint(table[1])\nprint(table[1][2])\nprint(table[-1][-1])\nprint(products[0][0])\nmixed = ["note", 4500, True]\nprint(mixed)'),
        ("list-more", 'a = [3, 1, 2]\nb = [5, 4]\nprint(a + b, a * 2)\nprint(sorted(a), a)\na.extend(b)\na.reverse()\nc = a.copy()\nc.clear()\nprint(a, c)'),
        ("list-str", 'text = "note,pen,stamp"\nwords = text.split(",")\nprint(words)\nprint(" / ".join(words))\nprint("hello world".split())\nprint(list("abc"))'),
        ("list-compare", 'names = ["kim", "lee"]\nnames[0] = "park"\nprint(names)\nword = "python"\nword[0] = "P"'),
        ("tuple", 'order = ("note", 4500, 2)\nprint(order[0])\nprint(order[1] * order[2])\nprint(order[1:])\nprint(type(order))'),
        ("tuple-err", 'order[1] = 5000'),
        ("orders", ORDERS + '\nprint(len(orders))\nprint(orders[1])\nprint(orders[1][0])\nprint(orders[2][1] * orders[2][2])'),
        ("tuple-more", 'product, price, qty = orders[2]\nprint(product, price, qty)\na, b = "kim", "lee"\na, b = b, a\nprint(a, b)\nprint(order.count(4500), order.index(2))\nprint(list(order))'),
        ("for-intro", 'for product in products:\n    print(product)'),
        ("for-orders", 'for product, price, qty in orders:\n    print(product, price, qty)'),
        ("for-total", 'total = 0\nfor product, price, qty in orders:\n    total += price * qty\n    print(product, total)\nprint("합계:", total)'),
        ("list-err1", 'products[3]'),
        ("list-err2", 'orders[0][3]'),
        ("list-err3", 'cart.remove("tape")'),
        ("for-err1", 'for product in products\n    print(product)'),
        ("for-err2", 'for product in products:\nprint(product)'),
    ],
    "examples": [
        ("ex-line", ORDERS + '\nproduct, price, qty = orders[0]\nprint(f"{\'product\':<10}{\'price\':>8}{\'qty\':>5}{\'amount\':>10}")\nprint(f"{\'상품명\':<10}{\'단가\':>8}{\'수량\':>5}{\'금액\':>10}")\nprint(f"{\'상품명\':<7}{\'단가\':>6}{\'수량\':>3}{\'금액\':>8}")\nprint(f"{product:<10}{price:>8,}{qty:>5}{price * qty:>10,}")'),
        ("ex-receipt", 'print("=" * 33)\nprint(f"{\'우리 문구 주문 내역\':^25}")\nprint("=" * 33)\nprint(f"{\'상품명\':<7}{\'단가\':>6}{\'수량\':>3}{\'금액\':>8}")\nprint("-" * 33)\ntotal = 0\nfor product, price, qty in orders:\n    print(f"{product:<10}{price:>8,}{qty:>5}{price * qty:>10,}")\n    total += price * qty\nprint("-" * 33)\nprint(f"{\'합계\':<6}{total:>25,}")\nprint("=" * 33)'),
        ("ex-memo", 'memo = "pen,stamp,pen,note,pen"\nitems = memo.split(",")\nitems.remove("note")\nitems.append("scissors")\nprint(f"주문 {len(items)}건, pen {items.count(\'pen\')}개")\nitems.sort()\nprint(" / ".join(items))'),
    ],
    # 아래 세 묶음은 슬라이드에 없고 사이트 실습에만 있어요.
    "none": [
        ("none", 'a = [3, 1, 2]\nb = a.sort()\nprint(a)\nprint(b)'),
    ],
    # 고쳐 보는 셀: 첫 셀이 처음 코드, 둘째 셀이 고친 답. practice.json의 expect는 고친 답의 출력이에요.
    "backup": [
        ("backup", 'cart = ["note", "pen"]\nbackup = cart\ncart.clear()\nprint("백업:", backup)'),
        ("backup-fixed", 'cart = ["note", "pen"]\nbackup = cart.copy()\ncart.clear()\nprint("백업:", backup)'),
    ],
    "unpack": [
        ("unpack-err", 'product, price = ("note", 4500, 2)'),
    ],
}
