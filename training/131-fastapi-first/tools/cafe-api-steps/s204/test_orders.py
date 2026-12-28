import pytest


def test_create_order(client, guest):
    res = client.post("/orders", json={"menuId": 1, "qty": 2}, headers=guest)
    assert res.status_code == 201
    assert res.json()["qty"] == 2
    assert res.json()["status"] == "접수"


def test_sold_out_is_400(client, guest):
    res = client.post("/orders", json={"menuId": 2}, headers=guest)
    assert res.status_code == 400
    assert res.json()["detail"] == "라떼는 품절이에요"
    assert client.get("/orders", headers=guest).json() == []


@pytest.mark.parametrize("qty, status", [(0, 422), (1, 201), (10, 201), (11, 422)])
def test_qty_limits(client, guest, qty, status):
    res = client.post("/orders", json={"menuId": 1, "qty": qty}, headers=guest)
    assert res.status_code == status


def test_ordered_menu_cannot_be_deleted(client, guest, owner):
    client.post("/orders", json={"menuId": 1}, headers=guest)
    res = client.delete("/menus/1", headers=owner)
    assert res.status_code == 400


def test_order_memo(client, guest):
    body = {"menuId": 1, "memo": "얼음 빼 주세요"}
    res = client.post("/orders", json=body, headers=guest)
    assert res.json()["memo"] == "얼음 빼 주세요"
