PRICES = {"아메리카노": 4000, "라떼": 4500, "레몬 에이드": 5000}
HOURS = {"평일": "오전 8시부터 오후 9시까지", "주말": "오전 10시부터 오후 8시까지"}


def get_price(menu: str) -> str:
    """메뉴 이름을 받아 가격을 알려 줘요.

    Args:
        menu: 메뉴 이름. 아메리카노, 라떼, 레몬 에이드 중 하나예요.
    """
    if menu not in PRICES:
        return f"'{menu}'은(는) 메뉴에 없어요."
    return f"{menu}은(는) {PRICES[menu]}원이에요."


def get_hours(day: str) -> str:
    """요일 종류를 받아 영업시간을 알려 줘요.

    Args:
        day: 평일 또는 주말
    """
    return HOURS.get(day, "평일 또는 주말로 물어봐 주세요.")


# 모델이 고른 이름으로 진짜 함수를 찾는 표예요.
TOOLS = {"get_price": get_price, "get_hours": get_hours}
