import sys

for line in sys.stdin:
    menu, won = line.split()
    print("#" * (int(won) // 1000), menu)
