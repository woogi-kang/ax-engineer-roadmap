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


print("=== 1. in과 not in")
P1 = ['products = ["note", "pen", "stamp"]\nprint(products.count("tape"))\nproducts.index("tape")',
 'print("pen" in products)\nprint("tape" in products)\nprint("tape" not in products)\nprint("pen" not in products)',
 'order = ("note", 4500, 2)\nprint(4500 in order)\nprint("4500" in order)',
 'word = "python"\nprint("th" in word)\nprint("pt" in word)\nprint("P" in word)',
 'has_both = "pen" in products and "stamp" in products\nprint(has_both)\nprint("tape" in products or "scissors" in products)\nprint(not "tape" in products)',
 'orders = [("note", 4500, 2), ("pen", 5000, 1), ("stamp", 6500, 3)]\nprint(("stamp", 6500, 3) in orders)\nprint("stamp" in orders)\nprint("stamp" in orders[2])',
 '3 in word']
P2 = ['kim = [90, 85, 77]\nlee = [70, 95, 88]\npark = [60, 75, 99]\nprint(sum(kim) + sum(lee) + sum(park))',
 'scores = [[90, 85, 77],\n          [70, 95, 88],\n          [60, 75, 99]]\nprint(scores)\nprint(len(scores))\nprint(len(scores[0]))',
 'print(scores[1])\nprint(scores[1][2])\nprint(scores[0][0])\nprint(scores[-1][-1])',
 'scores[0][1] = 100\nprint(scores[0])\nscores[2] = [65, 80, 90]\nprint(scores)',
 'for row in scores:\n    print(row, "합계:", sum(row), "최고:", max(row))',
 'eng = []\nfor row in scores:\n    eng.append(row[1])\nprint(eng)\nprint("영어 합계:", sum(eng))',
 'total = 0\ncount = 0\nfor row in scores:\n    total += sum(row)\n    count += len(row)\nprint("전체 합계:", total)\nprint("점수 개수:", count)\nprint(f"평균: {total / count:.1f}")',
 'print(scores[:2])\nprint(scores[1][:2])\nprint(scores[0][::-1])',
 'print(95 in scores)\nprint(95 in scores[1])\nprint([70, 95, 88] in scores)\nfor row in scores:\n    print(row, 100 in row)',
 'scores.append([80, 70, 60])\nprint(len(scores))\nfor row in scores:\n    row.append(0)\nfor row in scores:\n    print(row)',
 'board = [[0] * 3] * 3\nboard[0][0] = 9\nprint(board)',
 'board = [[0, 0, 0],\n         [0, 0, 0],\n         [0, 0, 0]]\nboard[0][0] = 9\nprint(board)',
 'scores[5][0]', 'scores[0][9]', 'kor, eng, math = scores[0]']
P3 = ['students = [["kim", 90, 85, 77],\n            ["lee", 70, 95, 88],\n            ["park", 60, 75, 99]]\nprint(f"{\'name\':<6}{\'kor\':>5}{\'eng\':>5}{\'math\':>5}")\nprint("-" * 21)\nfor name, kor, eng, math in students:\n    print(f"{name:<6}{kor:>5}{eng:>5}{math:>5}")',
 'seats = [["O", "O", "X", "O"],\n         ["X", "O", "O", "O"],\n         ["O", "X", "X", "O"]]\nseats[0][1] = "X"\nfor row in seats:\n    print(" ".join(row))\nprint(seats[2].count("X"))\nprint(len(seats) * len(seats[0]))',
 'products = ["note", "pen", "stamp"]\nsales = [[12, 8, 5],\n         [10, 9, 7],\n         [15, 11, 4]]\nfor row in sales:\n    print(row, "하루 합계:", sum(row))\ncol = products.index("pen")\npen = []\nfor row in sales:\n    pen.append(row[col])\nprint("pen:", pen, "합계:", sum(pen))']
run(P1)
print("=== 2. 2차원 리스트")
run(P2)
print("=== 3. 실제로 써 보기")
run(P3)
print("=== 4. 실습 화면에만 있는 셀")
# 고쳐 보는 셀: 첫 셀이 처음 코드, 둘째 셀이 고친 답. practice.json의 expect는 고친 답의 출력이에요.
SEATS = '\nseats[0][1] = "X"\nfor row in seats:\n    print(" ".join(row))'
run(['seats = [["O"] * 4] * 3' + SEATS, 'seats = [["O"] * 4, ["O"] * 4, ["O"] * 4]' + SEATS])
