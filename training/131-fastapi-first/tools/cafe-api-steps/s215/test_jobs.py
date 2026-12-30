import worker


def test_report_runs_later(client, owner, monkeypatch):
    monkeypatch.setattr(worker, "ORDER_COUNTS", [4, 4])
    res = client.post("/reports", headers=owner)
    assert res.status_code == 202
    place = res.headers["Location"]
    assert client.get(place, headers=owner).json()["status"] == "기다리는 중"
    worker.work_once()
    job = client.get(place, headers=owner).json()
    assert (job["status"], job["result"]) == ("끝", "[19800, 19800]")


def test_half_done_job_comes_back(client, owner, monkeypatch):
    monkeypatch.setattr(worker, "ORDER_COUNTS", [4])
    place = client.post("/reports", headers=owner).headers["Location"]
    worker.jobs.store.lmove("jobs:waiting", "jobs:working", "RIGHT", "LEFT")
    worker.bring_back()
    worker.work_once()
    assert client.get(place, headers=owner).json()["status"] == "끝"


def test_order_leaves_receipt_job(client, guest, monkeypatch):
    sent = []
    monkeypatch.setattr(worker, "send_receipt", lambda order_id: sent.append(order_id) or "보냄")
    order = client.post("/orders", json={"menuId": 1}, headers=guest).json()
    worker.work_once()
    assert sent == [order["id"]]


def test_failed_job_keeps_reason(client, owner, monkeypatch):
    def broken(count):
        raise ValueError("계산을 못 했어요")

    monkeypatch.setattr(worker, "total_sales", broken)
    place = client.post("/reports", headers=owner).headers["Location"]
    worker.work_once()
    job = client.get(place, headers=owner).json()
    assert (job["status"], job["result"]) == ("실패", "계산을 못 했어요")


def test_missing_job_is_404(client, owner):
    assert client.get("/jobs/99", headers=owner).status_code == 404
