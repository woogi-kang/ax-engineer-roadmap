import pytest


def order(client, headers, product_id=1):
    return client.post("/orders", json={"productId": product_id}, headers=headers).json()["id"]


def test_newest_first_with_product_name(client, customer):
    first, last = order(client, customer, 1), order(client, customer, 3)
    lines = client.get("/orders", headers=customer).json()["items"]
    assert [line["id"] for line in lines] == [last, first]
    assert [line["productName"] for line in lines] == ["필통", "스프링노트"]


def test_read_the_rest_with_before(client, customer):
    ids = [order(client, customer) for _ in range(3)]
    page = client.get("/orders?limit=2", headers=customer).json()
    assert [line["id"] for line in page["items"]] == [ids[2], ids[1]]
    assert page["nextBefore"] == ids[1]
    rest = client.get(f"/orders?limit=2&before={page['nextBefore']}", headers=customer).json()
    assert [line["id"] for line in rest["items"]] == [ids[0]]
    assert rest["nextBefore"] is None


@pytest.mark.parametrize("limit, status", [(0, 422), (1, 200), (100, 200), (101, 422)])
def test_limit_range(client, customer, limit, status):
    assert client.get(f"/orders?limit={limit}", headers=customer).status_code == status


def test_pages_hold_only_my_orders(client, customer, admin):
    order(client, admin)
    mine = order(client, customer)
    order(client, admin)
    lines = client.get("/orders?limit=100", headers=customer).json()["items"]
    assert [line["id"] for line in lines] == [mine]
    assert len(client.get("/orders?limit=100", headers=admin).json()["items"]) == 3
