from psycopg_pool import PoolTimeout

from conftest import login
from db import get_conn
from main import app


def order(client, headers):
    return client.post("/orders", json={"productId": 1}, headers=headers).json()["id"]


def test_cancel_order(client, customer):
    order_id = order(client, customer)
    assert client.get(f"/orders/{order_id}", headers=customer).status_code == 200
    res = client.delete(f"/orders/{order_id}", headers=customer)
    assert res.status_code == 204
    assert res.content == b""
    assert client.delete(f"/orders/{order_id}", headers=customer).status_code == 404


def test_done_order_is_409(client, customer, admin):
    order_id = order(client, customer)
    client.patch(f"/orders/{order_id}", json={"status": "완료"}, headers=admin)
    assert client.delete(f"/orders/{order_id}", headers=customer).status_code == 409


def test_other_order_is_404(client, customer):
    order_id = order(client, customer)
    other = login(client, "바다")
    assert client.get(f"/orders/{order_id}", headers=other).status_code == 404
    assert client.delete(f"/orders/{order_id}", headers=other).status_code == 404
    assert client.get(f"/orders/{order_id}", headers=customer).status_code == 200


def test_old_address_keeps_order(client, customer):
    res = client.post("/order", json={"productId": 1}, headers=customer)
    assert res.status_code == 201
    assert len(client.get("/orders", headers=customer).json()["items"]) == 1


def test_database_down_is_503(client):
    def no_conn():
        raise PoolTimeout

    app.dependency_overrides[get_conn] = no_conn
    res = client.get("/products/1")
    assert res.status_code == 503
    assert res.headers["Retry-After"] == "10"
