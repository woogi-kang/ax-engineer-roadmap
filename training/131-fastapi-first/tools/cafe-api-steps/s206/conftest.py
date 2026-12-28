from contextlib import nullcontext

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

import chat
import kitchen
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
def client(conn, monkeypatch):
    def get_test_conn():
        return conn

    app.dependency_overrides[get_conn] = get_test_conn
    monkeypatch.setattr(kitchen, "connect", lambda: nullcontext(conn))
    monkeypatch.setattr(chat, "connect", lambda: nullcontext(conn))
    monkeypatch.setattr(kitchen, "SECONDS", 1)
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def login(client, name):
    client.post("/users", json={"name": name, "password": "cafe-pass-1"})
    res = client.post("/token", data={"username": name, "password": "cafe-pass-1"})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture
def guest(client):
    return login(client, "하늘")


@pytest.fixture
def owner(client, conn):
    headers = login(client, "사장님")
    conn.execute("UPDATE users SET is_admin = true WHERE name = %s", ("사장님",))
    return headers
