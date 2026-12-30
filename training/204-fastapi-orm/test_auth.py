from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy import text

from conftest import login
from settings import settings


def test_no_token_is_401(client):
    res = client.post("/orders", json={"productId": 1})
    assert res.status_code == 401


def test_wrong_password_is_401(client, customer):
    res = client.post("/token", data={"username": "하늘", "password": "틀린 비밀번호"})
    assert res.status_code == 401
    assert res.json()["detail"] == "이름이나 비밀번호가 달라요"


def test_unknown_name_gets_same_answer(client):
    res = client.post("/token", data={"username": "없는 고객", "password": "shop-pass-1"})
    assert res.status_code == 401
    assert res.json()["detail"] == "이름이나 비밀번호가 달라요"


def test_same_name_is_400(client, customer):
    res = client.post("/users", json={"name": "하늘", "password": "shop-pass-1"})
    assert res.status_code == 400


def test_password_is_not_stored_or_returned(client, conn):
    res = client.post("/users", json={"name": "바다", "password": "shop-pass-1"})
    assert set(res.json()) == {"id", "name", "isAdmin"}
    row = conn.execute(text("SELECT password_hash FROM users WHERE name = '바다'")).one()
    assert "shop-pass-1" not in row.password_hash


def test_expired_token_is_401(client, customer):
    me = client.get("/users/me", headers=customer).json()
    end = datetime.now(timezone.utc) - timedelta(minutes=1)
    old = jwt.encode({"sub": str(me["id"]), "exp": end}, settings.secret_key, algorithm="HS256")
    res = client.get("/users/me", headers={"Authorization": f"Bearer {old}"})
    assert res.status_code == 401


def test_token_signed_with_other_key_is_401(client, customer):
    me = client.get("/users/me", headers=customer).json()
    end = datetime.now(timezone.utc) + timedelta(minutes=30)
    fake = jwt.encode({"sub": str(me["id"]), "exp": end}, "x" * 32, algorithm="HS256")
    res = client.get("/users/me", headers={"Authorization": f"Bearer {fake}"})
    assert res.status_code == 401


def test_customer_cannot_change_products(client, customer):
    body = {"name": "볼펜", "price": 100}
    assert client.post("/products", json=body, headers=customer).status_code == 403
    assert client.put("/products/2", json=body, headers=customer).status_code == 403
    assert client.delete("/products/2", headers=customer).status_code == 403


def test_orders_show_only_mine(client, customer, admin):
    other = login(client, "바다")
    client.post("/orders", json={"productId": 1}, headers=customer)
    client.post("/orders", json={"productId": 3}, headers=other)
    mine = client.get("/orders", headers=customer).json()
    assert [o["productId"] for o in mine] == [1]
    assert len(client.get("/orders", headers=admin).json()) == 2
