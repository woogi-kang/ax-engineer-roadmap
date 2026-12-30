import worker


def test_report_runs_later(client, admin, monkeypatch):
    monkeypatch.setattr(worker, "ORDER_COUNTS", [4, 4])
    res = client.post("/reports", headers=admin)
    assert res.status_code == 202
    place = res.headers["Location"]
    assert client.get(place, headers=admin).json()["status"] == "기다리는 중"
    worker.work_once()
    job = client.get(place, headers=admin).json()
    assert (job["status"], job["result"]) == ("끝", "[19800, 19800]")


def test_half_done_job_comes_back(client, admin, monkeypatch):
    monkeypatch.setattr(worker, "ORDER_COUNTS", [4])
    place = client.post("/reports", headers=admin).headers["Location"]
    worker.jobs.store.lmove("jobs:waiting", "jobs:working", "RIGHT", "LEFT")
    worker.bring_back()
    worker.work_once()
    assert client.get(place, headers=admin).json()["status"] == "끝"


def test_order_leaves_receipt_job(client, customer, monkeypatch):
    sent = []
    monkeypatch.setattr(worker, "send_receipt", lambda order_id: sent.append(order_id) or "보냄")
    order = client.post("/orders", json={"productId": 1}, headers=customer).json()
    worker.work_once()
    assert sent == [order["id"]]


def test_failed_job_keeps_reason(client, admin, monkeypatch):
    def broken(count):
        raise ValueError("계산을 못 했어요")

    monkeypatch.setattr(worker, "total_sales", broken)
    place = client.post("/reports", headers=admin).headers["Location"]
    worker.work_once()
    job = client.get(place, headers=admin).json()
    assert (job["status"], job["result"]) == ("실패", "계산을 못 했어요")


def test_missing_job_is_404(client, admin):
    assert client.get("/jobs/99", headers=admin).status_code == 404
