PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}


def total(order: dict) -> int:
    result = 0
    for menu, qty in order.items():
        result += PRICES[menu] * qty
    return result


print(total({"라떼": 2, "아메리카노": 1}))
