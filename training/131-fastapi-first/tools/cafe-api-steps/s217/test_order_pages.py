import pytest


def order(client, headers, menu_id=1):
    return client.post("/orders", json={"menuId": menu_id}, headers=headers).json()["id"]


def test_newest_first_with_menu_name(client, guest):
    first, last = order(client, guest, 1), order(client, guest, 3)
    lines = client.get("/orders", headers=guest).json()
    assert [line["id"] for line in lines] == [last, first]
    assert [line["menuName"] for line in lines] == ["모카", "아메리카노"]


def test_read_the_rest_with_before(client, guest):
    ids = [order(client, guest) for _ in range(3)]
    page = client.get("/orders?limit=2", headers=guest).json()
    assert [line["id"] for line in page] == [ids[2], ids[1]]
    rest = client.get(f"/orders?limit=2&before={ids[1]}", headers=guest).json()
    assert [line["id"] for line in rest] == [ids[0]]


@pytest.mark.parametrize("limit, status", [(0, 422), (1, 200), (100, 200), (101, 422)])
def test_limit_range(client, guest, limit, status):
    assert client.get(f"/orders?limit={limit}", headers=guest).status_code == status


def test_pages_hold_only_my_orders(client, guest, owner):
    order(client, owner)
    mine = order(client, guest)
    order(client, owner)
    lines = client.get("/orders?limit=100", headers=guest).json()
    assert [line["id"] for line in lines] == [mine]
    assert len(client.get("/orders?limit=100", headers=owner).json()) == 3
