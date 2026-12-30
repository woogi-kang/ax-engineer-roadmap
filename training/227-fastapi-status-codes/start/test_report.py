import sales


def test_customer_cannot_order_report(client, customer):
    assert client.post("/reports", headers=customer).status_code == 403


def test_total_sales():
    assert sales.total_sales(4) == 19800
