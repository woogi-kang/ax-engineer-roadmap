PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}


def total(order: dict) -> int:
    result = 0
    for product, qty in order.items():
        result += PRICES[product] * qty
    return result


print(total({"스프링노트": 2, "형광펜": 1}))
