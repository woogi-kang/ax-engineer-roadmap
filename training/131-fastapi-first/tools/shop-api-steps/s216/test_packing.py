import json

import packing


def read_events(res):
    lines = [line for line in res.text.split("\n") if line.startswith("data: ")]
    return [json.loads(line[6:]) for line in lines]


def test_done_order_leaves_packing(client, customer, admin):
    first = client.post("/orders", json={"productId": 1}, headers=customer).json()
    second = client.post("/orders", json={"productId": 3}, headers=customer).json()
    res = client.patch(f"/orders/{first['id']}", json={"status": "완료"}, headers=admin)
    assert res.json()["status"] == "완료"
    events = read_events(client.get("/packing/orders", headers=admin))
    assert [order["id"] for order in events] == [second["id"]]


def test_resume_after_last_order(client, customer, admin):
    first = client.post("/orders", json={"productId": 1}, headers=customer).json()
    second = client.post("/orders", json={"productId": 3}, headers=customer).json()
    headers = {**admin, "Last-Event-ID": str(first["id"])}
    events = read_events(client.get("/packing/orders", headers=headers))
    assert [order["id"] for order in events] == [second["id"]]


def test_customer_cannot_watch_or_change(client, customer):
    assert client.get("/packing/orders", headers=customer).status_code == 403
    assert client.patch("/orders/1", json={"status": "완료"}, headers=customer).status_code == 403


def test_unknown_status_is_422(client, admin):
    res = client.patch("/orders/1", json={"status": "몰라요"}, headers=admin)
    assert res.status_code == 422
