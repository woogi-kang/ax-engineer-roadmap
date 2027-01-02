import pytest


def test_create_order(client):
    res = client.post("/orders", json={"productId": 1, "qty": 2})
    assert res.status_code == 201
    assert res.json()["qty"] == 2
    assert res.json()["status"] == "접수"


def test_sold_out_is_400(client):
    res = client.post("/orders", json={"productId": 2})
    assert res.status_code == 400
    assert res.json()["detail"] == "볼펜 상품은 품절이에요"
    assert client.get("/orders").json() == []


@pytest.mark.parametrize("qty, status", [(0, 422), (1, 201), (10, 201), (11, 422)])
def test_qty_limits(client, qty, status):
    res = client.post("/orders", json={"productId": 1, "qty": qty})
    assert res.status_code == status


def test_ordered_product_cannot_be_deleted(client):
    client.post("/orders", json={"productId": 1})
    res = client.delete("/products/1")
    assert res.status_code == 400
