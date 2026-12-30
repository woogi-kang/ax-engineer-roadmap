import json

import kitchen


def read_events(res):
    lines = [line for line in res.text.split("\n") if line.startswith("data: ")]
    return [json.loads(line[6:]) for line in lines]


def test_done_order_leaves_kitchen(client, guest, owner):
    first = client.post("/orders", json={"menuId": 1}, headers=guest).json()
    second = client.post("/orders", json={"menuId": 3}, headers=guest).json()
    res = client.patch(f"/orders/{first['id']}", json={"status": "완료"}, headers=owner)
    assert res.json()["status"] == "완료"
    events = read_events(client.get("/kitchen/orders", headers=owner))
    assert [order["id"] for order in events] == [second["id"]]


def test_resume_after_last_order(client, guest, owner):
    first = client.post("/orders", json={"menuId": 1}, headers=guest).json()
    second = client.post("/orders", json={"menuId": 3}, headers=guest).json()
    headers = {**owner, "Last-Event-ID": str(first["id"])}
    events = read_events(client.get("/kitchen/orders", headers=headers))
    assert [order["id"] for order in events] == [second["id"]]


def test_guest_cannot_watch_or_change(client, guest):
    assert client.get("/kitchen/orders", headers=guest).status_code == 403
    assert client.patch("/orders/1", json={"status": "완료"}, headers=guest).status_code == 403


def test_unknown_status_is_422(client, owner):
    res = client.patch("/orders/1", json={"status": "몰라요"}, headers=owner)
    assert res.status_code == 422
