from sales import total_sales


def test_customer_cannot_read_sales(client, customer):
    assert client.get("/reports/sales", headers=customer).status_code == 403


def test_total_sales_counts_every_order():
    assert total_sales(6) == 4500 + 5000 + 5500 + 4800 + 4500 + 5000
