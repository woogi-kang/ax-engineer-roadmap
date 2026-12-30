"""The code of FastAPI 12강 (API 테스트) at every step. demo.py writes these files and runs them, gen.py draws them,
verify.py checks that the README teaches the same lines. The end is s190 of 131's shop-api-steps."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = os.path.join(HERE, "..", "..", "131-fastapi-first", "tools", "shop-api-steps")


def step(tag, name):
    return open(os.path.join(STEPS, tag, name), encoding="utf-8").read()


def swap(text, *pairs):
    for a, b in pairs:
        assert text.count(a) == 1, (text.count(a), a)
        text = text.replace(a, b)
    return text


CONFTEST, T_PRODUCTS, T_ORDERS = (step("s190", f) for f in ("conftest.py", "test_products.py", "test_orders.py"))
PRODUCTS, ORDERS, DB = (step("s189", f) for f in ("products.py", "orders.py", "db.py"))

TESTS = '''

def test_read_products():
    res = client.get("/products")
    assert len(res.json()) == 4


def test_create_product():
    res = client.post("/products", json={"name": "지우개", "price": 5200})
    assert res.status_code == 201
'''

# 1. the real database
FIRST = '''from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
''' + TESTS

# a request that must fail: nothing is written, so it can run any number of times
MISSING = '''

def test_missing_product_is_404():
    res = client.get("/products/999")
    assert res.status_code == 404
    assert res.json()["detail"] == "999번 상품은 없어요"
'''

HEAD = '''import psycopg
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from db import get_conn
from main import app
from settings import settings

TEST_DSN = settings.dsn.replace("dbname=shop_demo", "dbname=shop_test")
client = TestClient(app)
'''

# 2. shop_test through dependency_overrides, still with the COMMIT of the with block
SWAP = HEAD + '''

def get_test_conn():
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:
        yield conn


app.dependency_overrides[get_conn] = get_test_conn
''' + TESTS

# 3. the test holds the connection and rolls it back
ROLL = HEAD + '''

def test_read_products():
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:

        def get_test_conn():
            return conn

        app.dependency_overrides[get_conn] = get_test_conn
        res = client.get("/products")
        assert len(res.json()) == 4
        conn.rollback()
    app.dependency_overrides.clear()


def test_create_product():
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:

        def get_test_conn():
            return conn

        app.dependency_overrides[get_conn] = get_test_conn
        res = client.post("/products", json={"name": "지우개", "price": 5200})
        assert res.status_code == 201
        assert len(client.get("/products").json()) == 5
        conn.rollback()
    app.dependency_overrides.clear()
'''

# 4. the smallest fixture
FIXTURE = '''import psycopg
import pytest
from psycopg.rows import dict_row

from settings import settings


@pytest.fixture
def conn():
    dsn = settings.dsn.replace("dbname=shop_demo", "dbname=shop_test")
    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        yield conn
        conn.rollback()


def test_four_products(conn):
    rows = conn.execute("SELECT * FROM products").fetchall()
    assert len(rows) == 4
'''

# traps
ID_TRAP = swap(T_PRODUCTS, ('''    new_id = res.json()["id"]
    assert client.get(f"/products/{new_id}").json()["name"] == "지우개"
''', '''    assert res.json()["id"] == 5
'''))
NO_ARG = swap(T_PRODUCTS, ("def test_read_products(client):", "def test_read_products():"))
TYPO = swap(T_PRODUCTS, ("def test_read_products(client):", "def test_read_products(clinet):"))
NO_CLEAR = swap(CONFTEST, ("    app.dependency_overrides.clear()\n", ""))
REAL = '''from fastapi.testclient import TestClient

from main import app


def test_real_get_conn():
    res = TestClient(app).get("/products")
    assert res.status_code == 200
'''
WRONG_201 = swap(T_PRODUCTS, ("assert res.status_code == 201", "assert res.status_code == 200"))

# a colleague tidied two functions
BAD_PRODUCTS = swap(PRODUCTS, ("WHERE price <= %s", "WHERE price < %s"))
BAD_ORDERS = swap(ORDERS, ('''    if product is None:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
    if product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} 상품은 품절이에요")
''', '''    if product is None or product["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{order.productId}번 상품은 없어요")
'''))
# PUT without WHERE: no test covers it
BAD_PUT = swap(PRODUCTS, ("sold_out = %s WHERE id = %s\n", "sold_out = %s\n"),
               ("values = (body.name, body.price, body.soldOut, product_id)", "values = (body.name, body.price, body.soldOut)"))
T_PUT = '''def test_put_changes_one_product(client):
    client.put("/products/3", json={"name": "필통", "price": 5800})
    products = client.get("/products").json()
    assert [p["name"] for p in products] == ["스프링노트", "볼펜", "필통", "가위"]
'''
# get_conn that forgets to COMMIT: the tests never call it
NO_COMMIT = swap(DB, ('''    with psycopg.connect(settings.dsn, row_factory=dict_row) as conn:
        yield conn
''', '''    conn = psycopg.connect(settings.dsn, row_factory=dict_row)
    yield conn
    conn.close()
'''))
# a second request after a database error in the same test
ABORTED = '''def test_product_is_still_there(client):
    client.post("/orders", json={"productId": 1})
    client.delete("/products/1")
    assert client.get("/products/1").status_code == 200
'''
WHICH_DB = '''def test_uses_shop_test(conn):
    assert conn.info.dbname == "shop_test"
'''
