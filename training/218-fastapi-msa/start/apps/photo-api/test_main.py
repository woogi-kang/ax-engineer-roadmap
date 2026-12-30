import io

import httpx2
import psycopg
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from psycopg.rows import dict_row

import main
from main import app, get_conn, open_pool, settings

BOSS = {"Authorization": "Bearer boss"}


def shop(request):
    if request.url.path == "/users/me":
        token = request.headers["authorization"]
        if token not in ("Bearer boss", "Bearer haneul"):
            return httpx2.Response(401)
        return httpx2.Response(200, json={"isAdmin": token == "Bearer boss"})
    return httpx2.Response(200 if request.url.path == "/products/1" else 404)


def pretend(answer):
    return httpx2.Client(base_url="http://shop-api", transport=httpx2.MockTransport(answer))


@pytest.fixture
def client(monkeypatch, tmp_path):
    dsn = settings.dsn.replace("dbname=photo_demo", "dbname=photo_test")
    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        app.dependency_overrides[open_pool] = lambda: None
        app.dependency_overrides[get_conn] = lambda: conn
        monkeypatch.setattr(main, "shop_api", pretend(shop))
        monkeypatch.setattr(main, "BOX", tmp_path)
        with TestClient(app) as client:
            yield client
        app.dependency_overrides.clear()
        conn.rollback()


def send(client, headers=BOSS, product_id=1):
    file = io.BytesIO()
    Image.new("RGB", (1600, 1200), "tan").save(file, "JPEG")
    files = {"file": ("pen.jpg", file.getvalue(), "image/jpeg")}
    return client.post(f"/products/{product_id}/photos", files=files, headers=headers)


def test_admin_sends_and_board_asks(client):
    photo = send(client).json()
    assert client.get("/photos?productId=1&productId=2").json() == [photo]
    assert client.get(f"/photos/{photo['id']}").headers["content-type"] == "image/webp"


@pytest.mark.parametrize("token, status", [("Bearer haneul", 403), ("Bearer x", 401), ("", 401)])
def test_shop_api_says_who_can_send(client, token, status):
    assert send(client, {"Authorization": token}).status_code == status


def test_no_product_is_404(client):
    assert send(client, product_id=999).status_code == 404
    assert client.get("/photos?productId=999").json() == []


def test_cannot_send_when_shop_api_is_off(client, monkeypatch):
    def off(request):
        raise httpx2.ConnectError("꺼져 있어요")

    monkeypatch.setattr(main, "shop_api", pretend(off))
    assert send(client).status_code == 503
    assert client.get("/photos?productId=1").status_code == 200


def test_broken_shop_api_is_not_an_answer(client, monkeypatch):
    monkeypatch.setattr(main, "shop_api", pretend(lambda request: httpx2.Response(500)))
    assert send(client).status_code == 503
