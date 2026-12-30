import pytest

from order_rules import OrderError, check_order

MOCHA = {"name": "모카", "soldOut": False}
LATTE = {"name": "라떼", "soldOut": True}


def test_ok():
    check_order(MOCHA, 3, 2)


@pytest.mark.parametrize(
    "menu, menu_id, qty, reason",
    [
        (None, 99, 1, "99번 메뉴는 없어요"),
        (LATTE, 2, 1, "라떼는 품절이에요"),
        (MOCHA, 3, 0, "한 번에 1잔부터 10잔까지예요"),
        (MOCHA, 3, 11, "한 번에 1잔부터 10잔까지예요"),
    ],
)
def test_reject(menu, menu_id, qty, reason):
    with pytest.raises(OrderError, match=reason):
        check_order(menu, menu_id, qty)
