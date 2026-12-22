from report import at_least, read_orders, sales_by_menu


def test_same_menu_is_added_up():
    orders = [("라떼", 5000, 1), ("모카", 5500, 1), ("라떼", 5000, 2)]
    assert sales_by_menu(orders) == {"라떼": 15000, "모카": 5500}


def test_same_amount_stays():
    assert at_least({"라떼": 5000, "모카": 5500}, 5500) == {"모카": 5500}


def test_wrong_line_goes_to_bad():
    orders, bad = read_orders(["라떼 5000 2\n", "모카 5500 두잔\n"])
    assert orders == [("라떼", 5000, 2)]
    assert bad == ["모카 5500 두잔"]
