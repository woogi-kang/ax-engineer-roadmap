import pytest


def test_only_sent_values_change(client, admin):
    res = client.patch("/products/2", json={"price": 5300}, headers=admin)
    assert res.status_code == 200
    assert res.json() == {
        "id": 2, "name": "볼펜", "price": 5300, "soldOut": True, "memo": "1월 8일 입고"
    }


def test_null_clears_memo_only(client, admin):
    res = client.patch("/products/2", json={"memo": None}, headers=admin)
    assert res.json()["memo"] is None
    assert res.json()["name"] == "볼펜"


@pytest.mark.parametrize(
    "body, status",
    [
        ({}, 400),
        ({"price": None}, 422),
        ({"price": 0}, 422),
        ({"name": None}, 422),
        ({"soldOut": False}, 200),
    ],
)
def test_patch_limits(client, admin, body, status):
    assert client.patch("/products/2", json=body, headers=admin).status_code == status


def test_patch_missing_product_is_404(client, admin):
    assert client.patch("/products/99", json={"price": 5300}, headers=admin).status_code == 404


def test_customer_cannot_patch(client, customer):
    assert client.patch("/products/2", json={"price": 100}, headers=customer).status_code == 403


def test_list_is_new_after_patch(client, admin):
    client.get("/products")
    client.patch("/products/2", json={"price": 5300}, headers=admin)
    assert client.get("/products").json()[1]["price"] == 5300


def test_sale_preview_is_not_saved(client, admin):
    assert client.get("/products/2/sale?off=500", headers=admin).json()["price"] == 4500
    assert client.get("/products/2").json()["price"] == 5000
    assert client.get("/products/2/sale?off=5100", headers=admin).status_code == 400


def test_sale_news_does_not_leak(client):
    assert "할인 소식" in client.get("/alerts?sale=true").json()["kinds"]
    assert "할인 소식" not in client.get("/alerts").json()["kinds"]
