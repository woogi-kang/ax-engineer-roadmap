"""The code of FastAPI 12강 (API 테스트) at every step. demo.py writes these files and runs them, gen.py draws them,
verify.py checks that the README teaches the same lines. The end is s190 of 131's cafe-api-steps."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = os.path.join(HERE, "..", "..", "131-fastapi-first", "tools", "cafe-api-steps")


def step(tag, name):
    return open(os.path.join(STEPS, tag, name), encoding="utf-8").read()


def swap(text, *pairs):
    for a, b in pairs:
        assert text.count(a) == 1, (text.count(a), a)
        text = text.replace(a, b)
    return text


CONFTEST, T_MENUS, T_ORDERS = (step("s190", f) for f in ("conftest.py", "test_menus.py", "test_orders.py"))
MENUS, ORDERS, DB = (step("s189", f) for f in ("menus.py", "orders.py", "db.py"))

TESTS = '''

def test_read_menus():
    res = client.get("/menus")
    assert len(res.json()) == 4


def test_create_menu():
    res = client.post("/menus", json={"name": "유자차", "price": 5200})
    assert res.status_code == 201
'''

# 1. the real database
FIRST = '''from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
''' + TESTS

# a request that must fail: nothing is written, so it can run any number of times
MISSING = '''

def test_missing_menu_is_404():
    res = client.get("/menus/999")
    assert res.status_code == 404
    assert res.json()["detail"] == "999번 메뉴는 없어요"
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

def test_read_menus():
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:

        def get_test_conn():
            return conn

        app.dependency_overrides[get_conn] = get_test_conn
        res = client.get("/menus")
        assert len(res.json()) == 4
        conn.rollback()
    app.dependency_overrides.clear()


def test_create_menu():
    with psycopg.connect(TEST_DSN, row_factory=dict_row) as conn:

        def get_test_conn():
            return conn

        app.dependency_overrides[get_conn] = get_test_conn
        res = client.post("/menus", json={"name": "유자차", "price": 5200})
        assert res.status_code == 201
        assert len(client.get("/menus").json()) == 5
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


def test_four_menus(conn):
    rows = conn.execute("SELECT * FROM menus").fetchall()
    assert len(rows) == 4
'''

# traps
ID_TRAP = swap(T_MENUS, ('''    new_id = res.json()["id"]
    assert client.get(f"/menus/{new_id}").json()["name"] == "유자차"
''', '''    assert res.json()["id"] == 5
'''))
NO_ARG = swap(T_MENUS, ("def test_read_menus(client):", "def test_read_menus():"))
TYPO = swap(T_MENUS, ("def test_read_menus(client):", "def test_read_menus(clinet):"))
NO_CLEAR = swap(CONFTEST, ("    app.dependency_overrides.clear()\n", ""))
REAL = '''from fastapi.testclient import TestClient

from main import app


def test_real_get_conn():
    res = TestClient(app).get("/menus")
    assert res.status_code == 200
'''
WRONG_201 = swap(T_MENUS, ("assert res.status_code == 201", "assert res.status_code == 200"))

# a colleague tidied two functions
BAD_MENUS = swap(MENUS, ("WHERE price <= %s", "WHERE price < %s"))
BAD_ORDERS = swap(ORDERS, ('''    if menu is None:
        raise HTTPException(status_code=400, detail=f"{order.menuId}번 메뉴는 없어요")
    if menu["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{menu['name']}는 품절이에요")
''', '''    if menu is None or menu["soldOut"]:
        raise HTTPException(status_code=400, detail=f"{order.menuId}번 메뉴는 없어요")
'''))
# PUT without WHERE: no test covers it
BAD_PUT = swap(MENUS, ("sold_out = %s WHERE id = %s\n", "sold_out = %s\n"),
               ("values = (body.name, body.price, body.soldOut, menu_id)", "values = (body.name, body.price, body.soldOut)"))
T_PUT = '''def test_put_changes_one_menu(client):
    client.put("/menus/3", json={"name": "모카", "price": 5800})
    menus = client.get("/menus").json()
    assert [m["name"] for m in menus] == ["아메리카노", "라떼", "모카", "녹차"]
'''
# get_conn that forgets to COMMIT: the tests never call it
NO_COMMIT = swap(DB, ('''    with psycopg.connect(settings.dsn, row_factory=dict_row) as conn:
        yield conn
''', '''    conn = psycopg.connect(settings.dsn, row_factory=dict_row)
    yield conn
    conn.close()
'''))
# a second request after a database error in the same test
ABORTED = '''def test_menu_is_still_there(client):
    client.post("/orders", json={"menuId": 1})
    client.delete("/menus/1")
    assert client.get("/menus/1").status_code == 200
'''
WHICH_DB = '''def test_uses_shop_test(conn):
    assert conn.info.dbname == "shop_test"
'''
