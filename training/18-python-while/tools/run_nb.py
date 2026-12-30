"""Runs the notebook cells shown in the deck with the project's own kernel and prints each output.
Used by tools/demo.sh. Each run() is one fresh kernel, like opening the notebook and pressing Run All.
The infinite loop cell is stopped after one second, like pressing the stop button in VS Code."""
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


PRODUCTS = 'products = ["note", "pen", "stamp"]'
STOCK = 'stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 0}'

print("=== 1. 왜 필요한가")
run(['money = 10000\nfor n in [1, 2, 3]:\n    money -= 4500\n    print(f"{n}개째, 남은 돈 {money}원")',
     'money = 10000\ncount = 0\nwhile money >= 4500:\n    money -= 4500\n    count += 1\nprint(f"{count}개, 남은 돈 {money}원")'])

print("=== 2. range와 번호")
run(['print(range(5))\nprint(list(range(5)))\nprint(len(range(5)))',
     'print(list(range(1, 6)))\nprint(list(range(0, 10, 2)))\nprint(list(range(5, 0, -1)))\nprint(list(range(3, 3)))',
     'for i in range(3):\n    print("주문", i)\nfor i in range(1, 4):\n    print(f"{i}번 고객")',
     PRODUCTS + '\nfor i in range(len(products)):\n    print(i, products[i])',
     'i = 0\nfor name in products:\n    print(i, name)\n    i += 1',
     'for i, name in enumerate(products):\n    print(i, name)\nfor i, name in enumerate(products, 1):\n    print(f"{i}. {name}")',
     'print(list(enumerate(products)))'])

print("=== 3. while")
run(['count = 1\nwhile count <= 3:\n    print(f"{count}번째")\n    count += 1\nprint("끝, count는", count)',
     'stock = 3\nwhile stock > 0:\n    stock -= 1\n    print(f"주문 받았어요. 남은 재고 {stock}")\nprint("품절이에요")',
     'stock = 0\nwhile stock > 0:\n    stock -= 1\n    print("주문 받았어요")\nprint("품절이에요")',
     'for i in range(1, 4):\n    print(i)\ni = 1\nwhile i <= 3:\n    print(i)\n    i += 1'])
run(['count = 1\nwhile count <= 3:\n    print(count)'], timeout=1)

print("=== 4. break와 continue")
ORD = 'orders = ["note", "stamp", "pen", "scissors", "stamp"]\nsoldout = ["pen"]'
run([ORD + '\nfor o in orders:\n    if o in soldout:\n        print(f"{o} 품절, 주문을 멈춰요")\n        break\n    print(f"{o} 주문 받았어요")\nprint("끝")',
     'for o in orders:\n    if o in soldout:\n        print(f"{o} 품절, 건너뛰어요")\n        continue\n    print(f"{o} 주문 받았어요")\nprint("끝")',
     'for i in range(1, 6):\n    if i == 3:\n        break\n    print(i)\nprint("---")\nfor i in range(1, 6):\n    if i == 3:\n        continue\n    print(i)',
     'for o in orders:\n    if o in soldout:\n        print(f"{o} 품절, 건너뛰어요")\n    else:\n        print(f"{o} 주문 받았어요")\nprint("끝")',
     'left = 3\nn = 0\nwhile True:\n    if left == 0:\n        print("재고가 떨어졌어요")\n        break\n    left -= 1\n    n += 1\n    print(f"{n}번째 주문, 남은 재고 {left}")'])

print("=== 5. 합계와 중첩 반복")
run(['prices = [4500, 5000, 6500, 4500]\ntotal = 0\nfor p in prices:\n    total += p\nprint(total)\nprint(sum(prices))',
     'n = 0\nfor p in prices:\n    if p >= 5000:\n        n += 1\nprint(n)\nprint(prices.count(5000))',
     'big = []\nfor p in prices:\n    if p >= 5000:\n        big.append(p)\nprint(big)\nprint(len(big))',
     'big = prices[0]\nfor p in prices:\n    if p > big:\n        big = p\nprint(big)\nprint(max(prices), min(prices))',
     'for dan in range(2, 4):\n    for i in range(1, 4):\n        print(f"{dan} x {i} = {dan * i}")\n    print("---")',
     'scores = [[90, 85, 77],\n          [70, 95, 88],\n          [60, 75, 99]]\nfor i in range(len(scores)):\n    for j in range(len(scores[i])):\n        if scores[i][j] < 70:\n            print(f"{i}행 {j}열: {scores[i][j]}점")',
     'for row in scores:\n    for s in row:\n        if s < 80:\n            print("80점 아래", s, "찾음")\n            break\n    print("이 행 확인 끝", row)'])

print("=== 6. 자주 하는 실수와 실습")
run(['orders = ["pen", "pen", "note", "pen", "stamp"]\nfor o in orders:\n    if o == "pen":\n        orders.remove(o)\nprint(orders)',
     'orders = ["pen", "pen", "note", "pen", "stamp"]\nkeep = []\nfor o in orders:\n    if o != "pen":\n        keep.append(o)\nprint(keep)',
     'total = 0\nfor p in [4500, 5000, 6500]:\n    total += p\n    print(total)',
     'total = 0\nfor p in [4500, 5000, 6500]:\n    total += p\nprint(total)',
     'for p in [4500, 5000, 6500]:\n    total = 0\n    total += p\nprint(total)',
     PRODUCTS + '\nfor i in range(len(products) + 1):\n    print(products[i])',
     'print(list(range(1, 5)))\nprint(list(range(len(products))))'])
run(['stock = 5\norders = [2, 1, 3, 1]\nsold = 0\ni = 0\nwhile i < len(orders):\n    want = orders[i]\n    if want > stock:\n        print(f"{i + 1}번 고객 {want}개: 재고가 {stock}개뿐이에요")\n        break\n    stock -= want\n    sold += want\n    print(f"{i + 1}번 고객 {want}개, 남은 재고 {stock}")\n    i += 1\nprint(f"판매 {sold}개, 남은 재고 {stock}")',
     'stock = {"note": 2, "pen": 1, "stamp": 3}\norders = ["note", "pen", "note", "pen", "stamp"]\nfor o in orders:\n    if stock[o] == 0:\n        print(f"{o} 품절이에요. 주문을 멈춰요")\n        break\n    stock[o] -= 1\n    print(f"{o} 출고했어요. 남은 수 {stock[o]}")\nprint(stock)',
     'for dan in range(2, 10):\n    print(f"{dan}단", end=" ")\n    for i in range(1, 10):\n        print(f"{dan * i:>3}", end="")\n    print()',
     'answer = 37\nguesses = [50, 25, 37, 40]\ntries = 0\nfor g in guesses:\n    tries += 1\n    if g == answer:\n        print(f"{g}: 정답이에요. {tries}번 만에 맞혔어요")\n        break\n    elif g > answer:\n        print(f"{g}: 더 작아요")\n    else:\n        print(f"{g}: 더 커요")'])

print("=== 6. 실습 칸에만 있는 셀")
run(['orders = ["pen", "pen", "note", "pen", "stamp"]\nfor o in orders:\n    if o == "pen":\n        orders.remove(o)\n    print(o, orders)'])
# 고쳐 보는 칸: 첫 셀이 처음 코드(끝나지 않아요), 둘째 셀이 고친 답. practice.json의 expect는 고친 답의 출력이에요.
SKIP = ('stock = 5\norders = [2, 1, 3, 1]\ni = 0\nwhile i < len(orders):\n    want = orders[i]\n    if want > stock:\n'
        '        print(f"{i + 1}번 고객 {want}개: 재고가 모자라 건너뛰어요")\n        FIXcontinue\n    stock -= want\n'
        '    print(f"{i + 1}번 고객 {want}개, 남은 재고 {stock}")\n    i += 1\nprint("남은 재고", stock)')
run([SKIP.replace("FIX", "")], timeout=1)
run([SKIP.replace("FIX", "i += 1\n        ")])

print("=== README의 강의 글에만 있는 셀")
run(['replies = ["처리 중", "처리 중", "처리 중", "완료"]\nfor i in [0, 1, 2]:\n    print(f"{i + 1}번째 확인: {replies[i]}")',
     'i = 0\nwhile replies[i] != "완료":\n    i += 1\nprint(f"{i + 1}번째 확인에서 결제가 끝났어요")',
     'pins = ["1111", "2222", "3333", "1234"]\nfor count, pin in enumerate(pins, 1):\n    if pin == "1234":\n        print("로그인했어요")\n        break\n    print(f"{count}번 틀렸어요")\n    if count == 3:\n        print("더 시도할 수 없어요")\n        break'])
run(['orders = [2, 9, 1]\ni = 0\nwhile i < len(orders):\n    if orders[i] > 5:\n        print(f"{i + 1}번 고객은 건너뛰어요")\n        i += 1\n        continue\n    print(f"{i + 1}번 고객 {orders[i]}개")\n    i += 1'])
