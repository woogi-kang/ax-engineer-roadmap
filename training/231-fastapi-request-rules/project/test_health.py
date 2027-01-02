import psycopg

import health


class Pool:
    def __init__(self, conn):
        self.conn = conn

    def connection(self, timeout):
        if self.conn is None:
            raise psycopg.OperationalError("꺼졌어요")
        return self.conn


def test_health_follows_database(client, conn, monkeypatch):
    monkeypatch.setattr(health, "pool", Pool(None))
    assert client.get("/health").status_code == 503


def test_every_answer_has_number(client):
    res = client.get("/products/999")
    assert res.status_code == 404
    assert len(res.headers["X-Request-ID"]) == 8
