import pytest

from price import pay


@pytest.mark.parametrize("total, want", [
    (9999, 9999),
    (10000, 9000),
    (49999, 48999),
    (50000, 45000),
    (70000, 65000),
])
def test_pay(total, want):
    assert pay(total) == want


def test_minus_is_an_error():
    with pytest.raises(ValueError):
        pay(-500)
