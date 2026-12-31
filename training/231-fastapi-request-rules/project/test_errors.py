import pytest


@pytest.mark.parametrize(
    "method, path, status, code",
    [
        ("GET", "/products/99", 404, "NO_PRODUCT"),
        ("GET", "/product", 404, "NO_ADDRESS"),
        ("DELETE", "/orders", 405, "NO_METHOD"),
        ("GET", "/orders", 401, "LOGIN_REQUIRED"),
        ("GET", "/products/abc", 422, "WRONG_INPUT"),
    ],
)
def test_every_error_has_same_shape(client, method, path, status, code):
    res = client.request(method, path)
    assert res.status_code == status
    body = res.json()
    assert body["code"] == code
    assert isinstance(body["detail"], str)
    assert body["requestId"] == res.headers["X-Request-ID"]


def test_sold_out_code(client, customer):
    res = client.post("/orders", json={"productId": 2}, headers=customer)
    assert res.json()["code"] == "SOLD_OUT"


def test_fields_name_the_wrong_value(client, customer):
    res = client.post("/orders", json={"productId": 1, "qty": 0}, headers=customer)
    assert res.json()["fields"] == [{"name": "qty", "message": "1 이상으로 적어 주세요"}]


def test_password_does_not_come_back(client):
    res = client.post("/users", json={"name": "바다", "password": "sea-1"})
    assert res.status_code == 422
    assert "sea-1" not in res.text


def test_bug_has_same_shape(client, monkeypatch):
    monkeypatch.setattr("products.load", lambda key: 1 / 0)
    res = client.get("/products")
    assert res.status_code == 500
    assert res.json()["code"] == "SERVER_ERROR"


def test_docs_show_our_shape(client):
    responses = client.get("/openapi.json").json()["paths"]["/orders"]["post"]["responses"]
    assert "422" not in responses
    schema = responses["4XX"]["content"]["application/json"]["schema"]
    assert schema["$ref"].endswith("/ErrorBody")
