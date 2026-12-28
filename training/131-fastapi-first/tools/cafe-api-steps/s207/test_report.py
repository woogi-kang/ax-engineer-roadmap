from sales import total_sales


def test_guest_cannot_read_sales(client, guest):
    assert client.get("/reports/sales", headers=guest).status_code == 403


def test_total_sales_counts_every_order():
    assert total_sales(6) == 4500 + 5000 + 5500 + 4800 + 4500 + 5000
