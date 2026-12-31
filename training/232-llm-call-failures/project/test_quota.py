import pytest

import quota


@pytest.fixture(autouse=True)
def empty(monkeypatch):
    monkeypatch.setattr(quota, "conn", quota.connect(":memory:"))


def test_stop_at_limit():
    days = [quota.reserve("sora", 700) for _ in range(6)]
    assert [d is not None for d in days] == [True] * 4 + [False] * 2
    assert quota.used_today("sora") == 2800
    assert quota.reserve("haneul", 700)


def test_settle():
    day = quota.reserve("sora", 3000)
    assert quota.reserve("sora", 1) is None
    quota.settle(day, "sora", 3000, 200)
    assert quota.used_today("sora") == 200
    assert quota.reserve("sora", 2800)


def test_too_big():
    assert quota.reserve("sora", 3001) is None
    assert quota.used_today("sora") == 0
