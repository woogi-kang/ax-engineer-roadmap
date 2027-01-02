import sys

for line in sys.stdin:
    product, won = line.split()
    print("#" * (int(won) // 1000), product)
