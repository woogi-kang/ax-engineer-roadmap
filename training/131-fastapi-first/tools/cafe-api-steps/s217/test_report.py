import sales


def test_guest_cannot_order_report(client, guest):
    assert client.post("/reports", headers=guest).status_code == 403


def test_total_sales():
    assert sales.total_sales(4) == 19800
