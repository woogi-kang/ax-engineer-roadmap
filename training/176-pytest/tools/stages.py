"""강의에 나오는 파일을 단계별로 모아 뒀어요. 슬라이드, 실습 셀, demo.py, examples/가 모두 이 파일의 코드를 써요.

PRICE는 price.py, TEST는 test_price.py의 단계예요. REPORT는 파이썬 프로그래밍 18강에서 완성한 report.py이고
(examples/start/report.py), TEAM은 동료가 고친 report.py예요(examples/teammate/report.py는 "both").

    python3 tools/stages.py          파일 이름과 단계 이름을 모두 출력해요
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPORT = (ROOT / "175-python-cli" / "examples" / "shop-report" / "report.py").read_text("utf-8")
ORDERS = {n: (ROOT / "175-python-cli" / "examples" / "shop-report" / n).read_text("utf-8") for n in ("mon.txt", "tue.txt")}

# ---- price.py: 결제 금액을 반환하는 함수
PRICE = {
    "bug": '''def pay(total):
    if total > 10000:
        return total - 1000
    return total
''',
    "fixed": '''def pay(total):
    if total >= 10000:
        return total - 1000
    return total
''',
    "order": '''def pay(total):
    if total >= 10000:
        return total - 1000
    if total >= 50000:
        return total - 5000
    return total
''',
    "two": '''def pay(total):
    if total >= 50000:
        return total - 5000
    if total >= 10000:
        return total - 1000
    return total
''',
    "raise": '''def pay(total):
    if total < 0:
        raise ValueError("금액은 0 이상이어야 해요")
    if total >= 50000:
        return total - 5000
    if total >= 10000:
        return total - 1000
    return total
''',
}

LOOK = '''from price import pay

print(pay(4500))
print(pay(15000))
'''
ASSERT = '''from price import pay

assert pay(15000) == 14000
assert pay(10000) == 9000
'''

# ---- test_price.py
CASES = '''    (9999, 9999),
    (10000, 9000),
    (49999, 48999),
    (50000, 45000),
    (70000, 65000),
'''
ONE = '''from price import pay


def test_15000_gets_discount():
    assert pay(15000) == 14000
'''
TWO = ONE + '''

def test_10000_gets_discount():
    assert pay(10000) == 9000
'''
LOOP = '''from price import pay


def test_pay():
    for total, want in [
''' + "".join("    " + l + "\n" for l in CASES.rstrip("\n").split("\n")) + '''    ]:
        assert pay(total) == want
'''
PARAM = '''import pytest

from price import pay


@pytest.mark.parametrize("total, want", [
''' + CASES + '''])
def test_pay(total, want):
    assert pay(total) == want
'''
PLAIN = PARAM + '''

def test_minus_is_an_error():
    pay(-500)
'''
RAISES = PARAM + '''

def test_minus_is_an_error():
    with pytest.raises(ValueError):
        pay(-500)
'''
TEST = {
    "one": ONE,
    "noname": ONE.replace("def test_", "def check_"),
    "two": TWO,
    "wrong": ONE.replace("== 14000", "== 13500"),
    "loop": LOOP,
    "param": PARAM,
    "plain": PLAIN,
    "raises": RAISES,
    "wide": RAISES.replace("pytest.raises(ValueError)", "pytest.raises(Exception)").replace("        pay(-500)", "        pya(-500)"),
    "typo": RAISES.replace("        pay(-500)", "        pya(-500)"),
}

# ---- test_report.py
TEST_REPORT = '''from report import at_least, read_orders, sales_by_product


def test_same_product_is_added_up():
    orders = [("볼펜", 5000, 1), ("필통", 5500, 1), ("볼펜", 5000, 2)]
    assert sales_by_product(orders) == {"볼펜": 15000, "필통": 5500}


def test_same_amount_stays():
    assert at_least({"볼펜": 5000, "필통": 5500}, 5500) == {"필통": 5500}


def test_wrong_line_goes_to_bad():
    orders, bad = read_orders(["볼펜 5000 2\\n", "필통 5500 두개\\n"])
    assert orders == [("볼펜", 5000, 2)]
    assert bad == ["필통 5500 두개"]
'''
# 동료가 함수마다 주석을 추가하고 코드를 정리했어요. 정리하면서 두 줄이 달라졌어요
NOTES = {
    "def read_orders(lines):": "# 한 줄을 (상품, 가격, 수량)으로 바꿔요. 틀린 줄은 bad에 모아요",
    "def sales_by_product(orders):": "# 상품마다 팔린 금액을 모두 더해요",
    "def at_least(sales, minimum):": "# 기준 금액 이상 팔린 상품만 남겨요",
}
SUM_GOOD, SUM_BAD = "sales[product] = sales.get(product, 0) + price * qty", "sales[product] = price * qty"
MIN_GOOD, MIN_BAD = "if won >= minimum}", "if won > minimum}"
NOTED = REPORT
for line, note in NOTES.items():
    assert REPORT.count(line) == 1
    NOTED = NOTED.replace(line, note + "\n" + line)
assert REPORT.count(SUM_GOOD) == 1 and REPORT.count(MIN_GOOD) == 1
TEAM = {
    "both": NOTED.replace(SUM_GOOD, SUM_BAD).replace(MIN_GOOD, MIN_BAD),
    "half": NOTED.replace(MIN_GOOD, MIN_BAD),
    "ok": NOTED,
}

# examples/에 두는 파일
EXAMPLES = {
    "start": {"report.py": REPORT, **ORDERS},
    "teammate": {"report.py": TEAM["both"]},
    "shop-report": {"price.py": PRICE["raise"], "test_price.py": TEST["raises"], "report.py": TEAM["ok"], "test_report.py": TEST_REPORT, **ORDERS},
}

if __name__ == "__main__":
    print("price.py", *PRICE)
    print("test_price.py", *TEST)
