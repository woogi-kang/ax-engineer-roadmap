import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from db import get_session
from main import app
from settings import settings

engine = create_engine(settings.dsn.replace("/orm_demo", "/orm_test"))


@pytest.fixture
def conn():
    with engine.connect() as conn:
        conn.begin()
        yield conn
        conn.rollback()


@pytest.fixture
def client(conn):
    def get_test_session():
        with Session(conn, join_transaction_mode="create_savepoint") as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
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
    conn.execute(text("UPDATE users SET is_admin = true WHERE name = '사장님'"))
    return headers
