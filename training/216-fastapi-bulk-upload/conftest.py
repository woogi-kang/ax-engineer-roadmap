from contextlib import nullcontext

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient
from psycopg.rows import dict_row

import cache
import chat
import jobs
import packing
import products
import photos
import receipt
import shrink
from db import get_conn, open_pool
from main import app
from settings import settings


@pytest.fixture
def conn():
    dsn = settings.dsn.replace("dbname=shop_demo", "dbname=shop_test")
    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        yield conn
        conn.rollback()


@pytest.fixture
def client(conn, monkeypatch, tmp_path):
    def get_test_conn():
        return conn

    monkeypatch.setattr(settings, "redis_url", "redis://localhost:6379/1")
    store = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    store.flushdb()
    monkeypatch.setattr(cache, "store", store)
    monkeypatch.setattr(jobs, "store", store)
    app.dependency_overrides[get_conn] = get_test_conn
    app.dependency_overrides[open_pool] = lambda: None
    monkeypatch.setattr(products, "connect", lambda: nullcontext(conn))
    monkeypatch.setattr(receipt, "connect", lambda: nullcontext(conn))
    monkeypatch.setattr(packing, "connect", lambda: nullcontext(conn))
    monkeypatch.setattr(chat, "connect", lambda: nullcontext(conn))
    monkeypatch.setattr(packing, "SECONDS", 1)
    for box in ("BOX", "INBOX"):
        monkeypatch.setattr(photos, box, tmp_path / box)
        (tmp_path / box).mkdir()
    monkeypatch.setattr(shrink, "connect", lambda: nullcontext(conn))
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def login(client, name):
    client.post("/users", json={"name": name, "password": "shop-pass-1"})
    res = client.post("/token", data={"username": name, "password": "shop-pass-1"})
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture
def customer(client):
    return login(client, "하늘")


@pytest.fixture
def admin(client, conn):
    headers = login(client, "관리자")
    conn.execute("UPDATE users SET is_admin = true WHERE name = %s", ("관리자",))
    return headers
