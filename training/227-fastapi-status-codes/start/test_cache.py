import cache


def test_second_read_uses_cache(client, conn):
    client.get("/menus")
    conn.execute("UPDATE menus SET price = 100 WHERE id = 1")
    assert client.get("/menus").json()[0]["price"] == 4500


def test_change_clears_cache(client, owner):
    client.get("/menus")
    body = {"name": "아메리카노", "price": 4900}
    client.put("/menus/1", json=body, headers=owner)
    assert client.get("/menus").json()[0]["price"] == 4900


def test_menus_without_redis(client, monkeypatch):
    broken = cache.redis.Redis(host="localhost", port=1, retry=None)
    monkeypatch.setattr(cache, "store", broken)
    assert len(client.get("/menus").json()) == 4


def test_sixth_login_is_429(client, guest):
    form = {"username": "하늘", "password": "틀린 비밀번호"}
    codes = [client.post("/token", data=form).status_code for _ in range(6)]
    assert codes == [401, 401, 401, 401, 401, 429]


def test_right_password_resets_count(client, guest):
    wrong = {"username": "하늘", "password": "틀린 비밀번호"}
    right = {"username": "하늘", "password": "cafe-pass-1"}
    for _ in range(4):
        client.post("/token", data=wrong)
    assert client.post("/token", data=right).status_code == 200
    assert client.post("/token", data=wrong).status_code == 401
