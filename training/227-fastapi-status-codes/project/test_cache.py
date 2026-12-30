import cache


def test_second_read_uses_cache(client, conn):
    client.get("/products")
    conn.execute("UPDATE products SET price = 100 WHERE id = 1")
    assert client.get("/products").json()[0]["price"] == 4500


def test_change_clears_cache(client, admin):
    client.get("/products")
    body = {"name": "스프링노트", "price": 4900}
    client.put("/products/1", json=body, headers=admin)
    assert client.get("/products").json()[0]["price"] == 4900


def test_products_without_redis(client, monkeypatch):
    broken = cache.redis.Redis(host="localhost", port=1, retry=None)
    monkeypatch.setattr(cache, "store", broken)
    assert len(client.get("/products").json()) == 4


def test_sixth_login_is_429(client, customer):
    form = {"username": "하늘", "password": "틀린 비밀번호"}
    codes = [client.post("/token", data=form).status_code for _ in range(6)]
    assert codes == [401, 401, 401, 401, 401, 429]


def test_right_password_resets_count(client, customer):
    wrong = {"username": "하늘", "password": "틀린 비밀번호"}
    right = {"username": "하늘", "password": "shop-pass-1"}
    for _ in range(4):
        client.post("/token", data=wrong)
    assert client.post("/token", data=right).status_code == 200
    assert client.post("/token", data=wrong).status_code == 401
