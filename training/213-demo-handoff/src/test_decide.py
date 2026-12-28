from datetime import date

import pytest

from decide import decide
from extract import Item, Order
from replies import draft

TODAY = date(2026, 3, 10)


def make(menu="라떼", qty=10, day="14일", time="오후 2시", way="찾으러 감", change=False, diet=False):
    """빠진 것이 없는 주문이에요. 시험할 칸만 바꿔서 불러요."""
    return Order(change=change, diet=diet, items=[Item(menu=menu, qty=qty)], day=day, time=time, way=way)


# 조건 1. 합쳐서 30개까지는 접수, 31개부터 사람
@pytest.mark.parametrize("qty, want", [(29, "접수"), (30, "접수"), (31, "사람")])
def test_limit(qty, want):
    assert decide(make(qty=qty), TODAY)[0] == want


# 조건 2. 30개가 넘으면 빠진 것이 있어도 사람
def test_big_order_goes_first():
    assert decide(make(qty=40, time="없음"), TODAY)[0] == "사람"


# 조건 3. 케이크는 찾는 날 이틀 전까지 접수
@pytest.mark.parametrize("day, want", [("11일", "사람"), ("12일", "접수")])
def test_cake(day, want):
    assert decide(make(menu="딸기 케이크", qty=1, day=day), TODAY)[0] == want


# 조건 4. 못 먹는 음식, 변경, 취소, 불만은 언제나 사람
def test_diet_and_change():
    assert decide(make(diet=True), TODAY)[0] == "사람"
    assert decide(make(change=True, time="없음"), TODAY)[0] == "사람"


# 조건 5. 되물을 때는 빠진 것을 모두 적기
def test_missing_names():
    assert decide(make(day="없음", time="없음"), TODAY) == ("되묻기", "날짜, 시각")


# 조건 6. 3월 16일부터 배달은 받지 않고, 찾으러 올 수 있는지 되묻기
@pytest.mark.parametrize("day, want", [("15일", "접수"), ("16일", "되묻기")])
def test_delivery_ends(day, want):
    assert decide(make(day=day, way="배달"), TODAY)[0] == want


def test_no_delivery_reply():
    order = make(day="18일", way="배달")
    reply = draft(order, *decide(order, TODAY))
    assert "찾으러" in reply and "배달" in reply
