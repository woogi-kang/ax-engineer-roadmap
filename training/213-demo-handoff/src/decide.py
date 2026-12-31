import re
from datetime import date, timedelta

from extract import Order

LIMIT = 30  # 매니저가 혼자 정하는 개수
CAKE_DAYS = 2  # 케이크는 이틀 전까지
DELIVERY_ENDS = date(2026, 3, 16)  # 이날부터 배달을 하지 않아요
NO_DELIVERY = "배달 안 함"
WEEKDAYS = "월화수목금토일"


def to_date(text: str, today: date) -> date | None:
    """"내일", "14일", "3/13", "다음 주 금요일"을 날짜로 바꿔요. 모르면 None이에요."""
    for word, days in (("오늘", 0), ("내일", 1), ("모레", 2)):
        if word in text:
            return today + timedelta(days=days)
    try:
        found = re.search(r"(\d+)월 ?(\d+)일", text) or re.search(r"(\d+)/(\d+)", text)
        if found:
            return date(today.year, int(found[1]), int(found[2]))
        found = re.search(r"(\d+)일", text)
        if found:
            return today.replace(day=int(found[1]))
    except ValueError:  # 2월 30일처럼 없는 날짜
        return None
    found = re.search(r"([월화수목금토일])요일", text)
    if found:
        monday = today - timedelta(days=today.weekday())
        day = monday + timedelta(days=WEEKDAYS.index(found[1]))
        if "다음 주" in text or day < today:
            day += timedelta(days=7)
        return day
    return None


def missing(order: Order, today: date) -> list[str]:
    """접수에 꼭 필요한데 빠진 것의 이름이에요."""
    lost = []
    if not order.items or any(item.qty == 0 for item in order.items):
        lost.append("메뉴와 개수")
    if to_date(order.day, today) is None:
        lost.append("날짜")
    if order.time == "없음":
        lost.append("시각")
    if order.way == "없음":
        lost.append("받는 방법")
    return lost


def decide(order: Order, today: date) -> tuple[str, str]:
    """판정과 까닭을 돌려줘요."""
    if order.change:
        return "사람", "변경·취소·불만"
    if order.diet:
        return "사람", "못 먹는 음식"
    total = sum(item.qty for item in order.items)
    if total > LIMIT:
        return "사람", f"{total}개"
    day = to_date(order.day, today)
    if order.way == "배달" and day and day >= DELIVERY_ENDS:
        return "되묻기", NO_DELIVERY
    lost = missing(order, today)
    if lost:
        return "되묻기", ", ".join(lost)
    if any("케이크" in item.menu for item in order.items) and (day - today).days < CAKE_DAYS:
        return "사람", "케이크 이틀 전 지남"
    return "접수", ""
