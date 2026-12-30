import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

from db import get_conn
from main import app
from settings import settings


@pytest.fixture
def conn():
    dsn = settings.dsn.replace("dbname=shop_demo", "dbname=shop_test")
    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        yield conn
        conn.rollback()


@pytest.fixture
def client(conn):
    def get_test_conn():
        return conn

    app.dependency_overrides[get_conn] = get_test_conn
    yield TestClient(app)
    app.dependency_overrides.clear()
