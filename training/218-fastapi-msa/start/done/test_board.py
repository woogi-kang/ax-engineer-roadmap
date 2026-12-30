import httpx2
import pytest

import board


@pytest.fixture
def pretend(client, monkeypatch):
    def use(answer):
        fake = httpx2.Client(base_url="http://photo-api", transport=httpx2.MockTransport(answer))
        monkeypatch.setattr(board, "photo_api", fake)
        return client

    return use


def test_photos_go_next_to_their_product(pretend):
    photos = [{"id": 7, "productId": 1}, {"id": 9, "productId": 1}, {"id": 8, "productId": 3}]
    lines = pretend(lambda request: httpx2.Response(200, json=photos)).get("/board").json()
    assert [(line["id"], line["photoIds"]) for line in lines] == [(1, [7, 9]), (2, []), (3, [8]), (4, [])]


def test_asks_only_once(pretend):
    asked = []

    def answer(request):
        asked.append(request.url.params.get_list("productId"))
        return httpx2.Response(200, json=[])

    pretend(answer).get("/board")
    assert asked == [["1", "2", "3", "4"]]


def test_board_opens_without_photo_api(pretend):
    def answer(request):
        raise httpx2.ConnectError("꺼져 있어요")

    res = pretend(answer).get("/board")
    assert res.status_code == 200
    assert all(line["photoIds"] == [] for line in res.json())


def test_strange_answer_is_no_photo(pretend):
    res = pretend(lambda request: httpx2.Response(500)).get("/board")
    assert res.status_code == 200
