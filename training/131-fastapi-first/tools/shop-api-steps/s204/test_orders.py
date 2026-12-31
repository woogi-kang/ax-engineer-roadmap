import pytest


def test_create_order(client, customer):
    res = client.post("/orders", json={"productId": 1, "qty": 2}, headers=customer)
    assert res.status_code == 201
    assert res.json()["qty"] == 2
    assert res.json()["status"] == "접수"


def test_sold_out_is_400(client, customer):
    res = client.post("/orders", json={"productId": 2}, headers=customer)
    assert res.status_code == 400
    assert res.json()["detail"] == "볼펜 상품은 품절이에요"
    assert client.get("/orders", headers=customer).json() == []


@pytest.mark.parametrize("qty, status", [(0, 422), (1, 201), (10, 201), (11, 422)])
def test_qty_limits(client, customer, qty, status):
    res = client.post("/orders", json={"productId": 1, "qty": qty}, headers=customer)
    assert res.status_code == status


def test_ordered_product_cannot_be_deleted(client, customer, admin):
    client.post("/orders", json={"productId": 1}, headers=customer)
    res = client.delete("/products/1", headers=admin)
    assert res.status_code == 400


def test_order_memo(client, customer):
    body = {"productId": 1, "memo": "문 앞에 놓아 주세요"}
    res = client.post("/orders", json=body, headers=customer)
    assert res.json()["memo"] == "문 앞에 놓아 주세요"
