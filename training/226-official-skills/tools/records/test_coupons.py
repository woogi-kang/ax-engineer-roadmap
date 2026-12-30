def test_owner_makes_coupon(client, owner, guest):
    res = client.post("/coupons", json={"code": "HELLO", "discount": 1000}, headers=owner)
    assert res.status_code == 201
    found = client.get("/coupons", params={"code": "HELLO"}, headers=guest).json()
    assert [coupon["discount"] for coupon in found] == [1000]


def test_guest_cannot_make_coupon(client, guest):
    res = client.post("/coupons", json={"code": "HELLO", "discount": 1000}, headers=guest)
    assert res.status_code == 403


def test_short_code_is_422(client, guest):
    res = client.get("/coupons", params={"code": "HI"}, headers=guest)
    assert res.status_code == 422


def test_same_code_twice_is_400(client, owner):
    client.post("/coupons", json={"code": "HELLO", "discount": 1000}, headers=owner)
    res = client.post("/coupons", json={"code": "HELLO", "discount": 2000}, headers=owner)
    assert res.status_code == 400
