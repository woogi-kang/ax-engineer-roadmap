import pytest


def test_read_products(client):
    res = client.get("/products")
    assert res.status_code == 200
    assert len(res.json()) == 4


def test_read_products_max_price(client):
    res = client.get("/products?maxPrice=4800")
    names = [p["name"] for p in res.json()]
    assert names == ["스프링노트", "가위"]


def test_missing_product_is_404(client):
    res = client.get("/products/999")
    assert res.status_code == 404
    assert res.json()["detail"] == "999번 상품은 없어요"


def test_create_product(client, admin):
    res = client.post("/products", json={"name": "지우개", "price": 5200}, headers=admin)
    assert res.status_code == 201
    new_id = res.json()["id"]
    assert client.get(f"/products/{new_id}").json()["name"] == "지우개"


@pytest.mark.parametrize("price", [0, -100, "비싸요"])
def test_bad_price_is_422(client, admin, price):
    res = client.post("/products", json={"name": "지우개", "price": price}, headers=admin)
    assert res.status_code == 422
