import pytest
from psycopg_pool import PoolTimeout

from conftest import login
from db import get_conn
from main import app
from next_step import next_step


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
    assert len(client.get("/orders", headers=customer).json()) == 1


def test_database_down_is_503(client):
    def no_conn():
        raise PoolTimeout

    app.dependency_overrides[get_conn] = no_conn
    res = client.get("/products/1")
    assert res.status_code == 503
    assert res.headers["Retry-After"] == "10"


@pytest.mark.parametrize(
    "status, step",
    [
        (201, "그대로 쓰기"),
        (401, "다시 로그인하기"),
        (403, "멈추고 요청 고치기"),
        (409, "최신 내용 다시 받기"),
        (422, "멈추고 요청 고치기"),
        (429, "기다렸다 다시 보내기"),
        (503, "기다렸다 다시 보내기"),
        (None, "기다렸다 다시 보내기"),
    ],
)
def test_next_step(status, step):
    assert next_step(status) == step
