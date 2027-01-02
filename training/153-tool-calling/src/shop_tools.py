PRICES = {"형광펜": 4000, "스프링노트": 4500, "볼펜": 5000}
HOURS = {"평일": "오전 8시부터 오후 9시까지", "주말": "오전 10시부터 오후 8시까지"}


def get_price(product: str) -> str:
    """상품 이름을 받아 가격을 알려 줘요.

    Args:
        product: 상품 이름. 형광펜, 스프링노트, 볼펜 중 하나예요.
    """
    if product not in PRICES:
        return f"'{product}'은(는) 상품 목록에 없어요."
    return f"{product}은(는) {PRICES[product]}원이에요."


def get_hours(day: str) -> str:
    """요일 종류를 받아 수령 창구 운영 시간을 알려 줘요.

    Args:
        day: 평일 또는 주말
    """
    return HOURS.get(day, "평일 또는 주말로 물어봐 주세요.")


# 모델이 고른 도구 이름으로 실제 함수를 찾는 딕셔너리예요.
TOOLS = {"get_price": get_price, "get_hours": get_hours}
