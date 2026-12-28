import httpx2
import pytest

from delivery import get_client
from main import app

FEES = {"/quick": 3500, "/town": 3000, "/dawn": 2500}


def answer(request):
    path = request.url.path
    return httpx2.Response(200, json={"company": path, "fee": FEES[path]})


def dawn_is_late(request):
    if request.url.path == "/dawn":
        raise httpx2.ReadTimeout("2초가 지났어요")
    return answer(request)


def dawn_is_broken(request):
    if request.url.path == "/dawn":
        return httpx2.Response(500)
    return answer(request)


def everyone_is_off(request):
    raise httpx2.ConnectError("서버가 꺼졌어요")


@pytest.mark.parametrize(
    "company, fees",
    [
        (answer, [3500, 3000, 2500]),
        (dawn_is_late, [3500, 3000]),
        (dawn_is_broken, [3500, 3000]),
        (everyone_is_off, []),
    ],
)
def test_only_answered_fees(client, company, fees):
    async def get_fake_client():
        transport = httpx2.MockTransport(company)
        async with httpx2.AsyncClient(transport=transport, base_url="http://fee") as fake:
            yield fake

    app.dependency_overrides[get_client] = get_fake_client
    res = client.get("/delivery-fees")
    assert res.status_code == 200
    assert [f["fee"] for f in res.json()] == fees
