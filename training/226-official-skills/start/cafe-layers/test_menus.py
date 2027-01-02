import pytest


def test_read_menus(client):
    res = client.get("/menus")
    assert res.status_code == 200
    assert len(res.json()) == 4


def test_read_menus_max_price(client):
    res = client.get("/menus?maxPrice=4800")
    names = [m["name"] for m in res.json()]
    assert names == ["아메리카노", "녹차"]


def test_missing_menu_is_404(client):
    res = client.get("/menus/999")
    assert res.status_code == 404
    assert res.json()["detail"] == "999번 메뉴는 없어요"


def test_create_menu(client, owner):
    res = client.post("/menus", json={"name": "유자차", "price": 5200}, headers=owner)
    assert res.status_code == 201
    new_id = res.json()["id"]
    assert client.get(f"/menus/{new_id}").json()["name"] == "유자차"


@pytest.mark.parametrize("price", [0, -100, "비싸요"])
def test_bad_price_is_422(client, owner, price):
    res = client.post("/menus", json={"name": "유자차", "price": price}, headers=owner)
    assert res.status_code == 422
