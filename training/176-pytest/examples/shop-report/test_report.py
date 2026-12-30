from report import at_least, read_orders, sales_by_product


def test_same_product_is_added_up():
    orders = [("볼펜", 5000, 1), ("필통", 5500, 1), ("볼펜", 5000, 2)]
    assert sales_by_product(orders) == {"볼펜": 15000, "필통": 5500}


def test_same_amount_stays():
    assert at_least({"볼펜": 5000, "필통": 5500}, 5500) == {"필통": 5500}


def test_wrong_line_goes_to_bad():
    orders, bad = read_orders(["볼펜 5000 2\n", "필통 5500 두개\n"])
    assert orders == [("볼펜", 5000, 2)]
    assert bad == ["필통 5500 두개"]
