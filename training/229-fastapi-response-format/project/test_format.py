import pytest


def make_orders(client, headers, count):
    for _ in range(count):
        client.post("/orders", json={"productId": 1}, headers=headers)


@pytest.mark.parametrize("count, has_next", [(1, False), (2, False), (3, True)])
def test_next_only_when_more(client, customer, count, has_next):
    make_orders(client, customer, count)
    page = client.get("/orders?limit=2", headers=customer).json()
    assert len(page["items"]) == min(count, 2)
    assert (page["nextBefore"] is not None) == has_next


def test_empty_list_has_same_shape(client, customer):
    assert client.get("/orders", headers=customer).json() == {"items": [], "nextBefore": None}


def test_product_page(client):
    page = client.get("/v2/products?page=2&size=3").json()
    assert [product["id"] for product in page["items"]] == [4]
    assert (page["page"], page["size"], page["total"]) == (2, 3, 4)


def test_old_product_list_stays(client):
    assert [product["id"] for product in client.get("/products").json()] == [1, 2, 3, 4]


def test_cost_is_never_sent(client):
    assert "cost" not in client.get("/products/1").json()
    assert "cost" not in client.get("/v2/products").json()["items"][0]


def test_wrapped_failure_keeps_status(client):
    res = client.get("/wrapped/products/99")
    assert res.status_code == 404
    assert res.json() == {"success": False, "data": None, "error": {"message": "99번 상품은 없어요"}}
