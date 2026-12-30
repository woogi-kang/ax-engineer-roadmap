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
run(['''prices = [4500, 5000, 6500]
up = []
for p in prices:
    up.append(p + 500)
print(up)
print(list(map(lambda p: p + 500, prices)))''',
     '''numbers = [1, 2, 3]
print([x + 10 for x in numbers])'''])

print("=== 2. 만들기와 고르기")
run(['''prices = [4500, 5000, 6500, 3000]
up = []
for p in prices:
    up.append(p + 500)
print(up)
print(list(map(lambda p: p + 500, prices)))
print([p + 500 for p in prices])''',
     '''big = []
for p in prices:
    if p >= 5000:
        big.append(p)
print(big)
print(list(filter(lambda p: p >= 5000, prices)))
print([p for p in prices if p >= 5000])''',
     '''print([p * 9 // 10 for p in prices if p >= 5000])
print(list(map(lambda p: p * 9 // 10, filter(lambda p: p >= 5000, prices))))''',
     '''print(["비쌈" if p >= 5000 else "보통" for p in prices])''',
     '''print([p for p in prices if p >= 5000])
print([p if p >= 5000 else 0 for p in prices])'''])

print("=== 3. 여러 데이터에 쓰기")
run(['''names = ["pen", "scissors", "note"]
print([len(name) for name in names])
print([name[0] for name in names])
print([c for c in "pen"])
print([n * n for n in range(1, 6)])''',
     '''orders = [("kim", "pen", 2), ("lee", "stamp", 1), ("park", "note", 3), ("kim", "scissors", 1)]
print([o[0] for o in orders])
print([product for buyer, product, qty in orders if qty >= 2])''',
     '''prices = {"note": 4500, "pen": 5000, "stamp": 6500}
print({name: p * 11 // 10 for name, p in prices.items()})
stock = {"note": 3, "pen": 0, "stamp": 2}
print({name: n for name, n in stock.items() if n > 0})
print([name for name in stock if stock[name] == 0])''',
     '''buyers = {o[0] for o in orders}
print(len(buyers))
print(sorted(buyers))'''])

print("=== 4. 함수와 함께 쓰기")
run(['''prices = {"note": 4500, "pen": 5000, "stamp": 6500, "scissors": 4000}
cart = ["note", "stamp", "pen", "pen"]
print(sum([prices[name] for name in cart]))
print(max([len(name) for name in prices]))''',
     '''stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 5}
ok = [name for name in prices if stock[name] > 0]
print(ok)
print(sorted(ok, key=prices.get))
print(min(ok, key=prices.get))''',
     '''scores = [[90, 80], [70, 60]]
print([x for row in scores
       for x in row])'''])

print("=== 5. 오류와 함정")
run(['''prices = [4500, 5000, 6500, 3000]
print([p for p in prices if p >= 5000 else 0])''',
     '''[print(name) for name in ["pen", "note"]]''',
     '''prices = [4500, 5000, 6500, 3000]
print((p + 500 for p in prices))
print(list(p + 500 for p in prices))''',
     '''print([x + 10 for p in prices])'''])

print("=== 6. 실습")
run(['''prices = {"note": 4500, "pen": 5000, "stamp": 6500}
cart = ["pen", "stamp", "note"]
lines = [f"{name:<7}{prices[name]:>6,}원" for name in cart]
print("\\n".join(lines))
print(f"합계   {sum([prices[name] for name in cart]):>6,}원")''',
     '''prices = {"note": 4500, "pen": 5000, "stamp": 6500, "scissors": 4000}
stock = {"note": 3, "pen": 0, "stamp": 2, "scissors": 0}
soldout = [name for name in stock if stock[name] == 0]
print("품절:", ", ".join(soldout))
new_prices = {name: prices[name] * 11 // 10 for name in prices if stock[name] > 0}
print(new_prices)''',
     '''scores = [["kim", 92], ["lee", 78], ["park", 85], ["choi", 59]]
print([name for name, score in scores if score >= 80])
print(["합격" if score >= 60 else "재시험" for name, score in scores])
print(sum([score for name, score in scores]) / len(scores))
print(max(scores, key=lambda s: s[1])[0])'''])
