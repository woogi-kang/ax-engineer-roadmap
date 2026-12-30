PRICES = [4500, 5000, 5500, 4800]
ORDER_COUNTS = [20_000_000, 20_000_000, 20_000_000, 20_000_000]


def total_sales(count: int) -> int:
    total = 0
    for number in range(count):
        total += PRICES[number % 4]
    return total
