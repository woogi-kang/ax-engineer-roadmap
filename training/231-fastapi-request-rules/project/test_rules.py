from datetime import datetime

import pytest

COUPON = {
    "code": " new2027 ",
    "amount": 1000,
    "startsAt": "2027-01-01T00:00:00+09:00",
    "endsAt": "2027-01-08T00:00:00+09:00",
}


def test_wrong_name_is_422(client, customer):
    res = client.post("/orders", json={"productId": 1, "Qty": 5}, headers=customer)
    assert res.status_code == 422
    assert res.json()["fields"] == [{"name": "Qty", "message": "모르는 이름이에요"}]
    assert client.get("/orders", headers=customer).json()["items"] == []


def test_wrong_query_name_is_422(client, customer):
    assert client.get("/orders?Limit=5", headers=customer).status_code == 422


def test_filter_by_status(client, customer, admin):
    first = client.post("/orders", json={"productId": 1}, headers=customer).json()
    second = client.post("/orders", json={"productId": 3}, headers=customer).json()
    client.patch(f"/orders/{first['id']}", json={"status": "완료"}, headers=admin)
    page = client.get("/orders?status=접수", headers=customer).json()
    assert [line["id"] for line in page["items"]] == [second["id"]]


def test_names_stay_camel(client, customer):
    client.post("/orders", json={"productId": 1}, headers=customer)
    page = client.get("/orders", headers=customer).json()
    assert set(page) == {"items", "nextBefore"}
    assert set(page["items"][0]) == {"id", "productId", "qty", "status", "productName"}
    assert set(client.get("/products/1").json()) == {"id", "name", "price", "soldOut", "memo"}


@pytest.mark.parametrize("name", ["", "   "])
def test_blank_name_is_422(client, admin, name):
    res = client.post("/products", json={"name": name, "price": 5200}, headers=admin)
    assert res.status_code == 422


def test_create_coupon(client, admin):
    res = client.post("/coupons", json=COUPON, headers=admin)
    assert res.status_code == 201
    saved = res.json()
    assert saved["code"] == "NEW2027"
    assert datetime.fromisoformat(saved["startsAt"]) == datetime.fromisoformat(COUPON["startsAt"])
    assert client.get(f"/coupons/{saved['id']}", headers=admin).json() == saved
    assert client.post("/coupons", json=COUPON, headers=admin).json()["code"] == "CODE_TAKEN"


@pytest.mark.parametrize(
    "change, name, message",
    [
        ({"endsAt": "2026-12-01T00:00:00+09:00"}, "body", "끝나는 시각은 시작하는 시각보다 늦어야 해요"),
        ({"startsAt": "2027-01-01T00:00:00"}, "startsAt", "시간대까지 적어 주세요. 예: +09:00"),
        ({"code": "새해!"}, "code", "글자와 숫자만 적어 주세요"),
        ({"amount": 0}, "amount", "0보다 큰 수를 적어 주세요"),
    ],
)
def test_wrong_coupon(client, admin, change, name, message):
    res = client.post("/coupons", json=COUPON | change, headers=admin)
    assert res.status_code == 422
    assert res.json()["fields"] == [{"name": name, "message": message}]


def test_packing_names_stay_camel(client, customer, admin):
    client.post("/orders", json={"productId": 1}, headers=customer)
    text = client.get("/packing/orders", headers=admin).text
    assert '"productId"' in text and "product_id" not in text
