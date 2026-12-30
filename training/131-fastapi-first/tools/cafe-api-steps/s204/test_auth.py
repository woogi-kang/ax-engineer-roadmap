from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy import text

from conftest import login
from settings import settings


def test_no_token_is_401(client):
    res = client.post("/orders", json={"menuId": 1})
    assert res.status_code == 401


def test_wrong_password_is_401(client, guest):
    res = client.post("/token", data={"username": "하늘", "password": "틀린 비밀번호"})
    assert res.status_code == 401
    assert res.json()["detail"] == "이름이나 비밀번호가 달라요"


def test_unknown_name_gets_same_answer(client):
    res = client.post("/token", data={"username": "없는 손님", "password": "cafe-pass-1"})
    assert res.status_code == 401
    assert res.json()["detail"] == "이름이나 비밀번호가 달라요"


def test_same_name_is_400(client, guest):
    res = client.post("/users", json={"name": "하늘", "password": "cafe-pass-1"})
    assert res.status_code == 400


def test_password_is_not_stored_or_returned(client, conn):
    res = client.post("/users", json={"name": "바다", "password": "cafe-pass-1"})
    assert set(res.json()) == {"id", "name", "isAdmin"}
    row = conn.execute(text("SELECT password_hash FROM users WHERE name = '바다'")).one()
    assert "cafe-pass-1" not in row.password_hash


def test_expired_token_is_401(client, guest):
    me = client.get("/users/me", headers=guest).json()
    end = datetime.now(timezone.utc) - timedelta(minutes=1)
    old = jwt.encode({"sub": str(me["id"]), "exp": end}, settings.secret_key, algorithm="HS256")
    res = client.get("/users/me", headers={"Authorization": f"Bearer {old}"})
    assert res.status_code == 401


def test_token_signed_with_other_key_is_401(client, guest):
    me = client.get("/users/me", headers=guest).json()
    end = datetime.now(timezone.utc) + timedelta(minutes=30)
    fake = jwt.encode({"sub": str(me["id"]), "exp": end}, "x" * 32, algorithm="HS256")
    res = client.get("/users/me", headers={"Authorization": f"Bearer {fake}"})
    assert res.status_code == 401


def test_guest_cannot_change_menus(client, guest):
    body = {"name": "라떼", "price": 100}
    assert client.post("/menus", json=body, headers=guest).status_code == 403
    assert client.put("/menus/2", json=body, headers=guest).status_code == 403
    assert client.delete("/menus/2", headers=guest).status_code == 403


def test_orders_show_only_mine(client, guest, owner):
    other = login(client, "바다")
    client.post("/orders", json={"menuId": 1}, headers=guest)
    client.post("/orders", json={"menuId": 3}, headers=other)
    mine = client.get("/orders", headers=guest).json()
    assert [o["menuId"] for o in mine] == [1]
    assert len(client.get("/orders", headers=owner).json()) == 2
