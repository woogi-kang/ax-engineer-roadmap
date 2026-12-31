import asyncio

import httpx2
import pytest

import call
from pace import Pace


def run(monkeypatch, *responses):
    """정해 둔 응답을 차례로 보내는 가짜 서버에 요청하고 (결과, 보낸 횟수, 기다린 시간)을 반환해요."""
    left, waits = list(responses), []
    monkeypatch.setattr(call, "wait_time", lambda n, after=0: waits.append(after) or 0)

    async def main():
        transport = httpx2.MockTransport(lambda request: left.pop(0))
        async with httpx2.AsyncClient(base_url="http://model", transport=transport) as client:
            return await call.send(client, {})

    try:
        result = asyncio.run(main())
    except call.CallFailed as error:
        result = error
    return result, len(responses) - len(left), waits


def reply(status, **headers):
    return httpx2.Response(status, json={"ok": True}, headers={k.replace("_", "-"): v for k, v in headers.items()})


@pytest.mark.parametrize("status", [408, 409, 429, 500, 503, 529])
def test_retry(monkeypatch, status):
    result, sent, _ = run(monkeypatch, reply(status), reply(200))
    assert (result, sent) == ({"ok": True}, 2)


@pytest.mark.parametrize("status, fatal", [(400, False), (413, False), (401, True), (403, True), (404, True)])
def test_no_retry(monkeypatch, status, fatal):
    result, sent, _ = run(monkeypatch, reply(status), reply(200))
    assert (result.status, result.fatal, sent) == (status, fatal, 1)


def test_empty_credit(monkeypatch):
    result, sent, _ = run(monkeypatch, reply(429, x_should_retry="false"), reply(200))
    assert (result.fatal, sent) == (True, 1)


def test_four_tries(monkeypatch):
    result, sent, waits = run(monkeypatch, *[reply(529)] * 5)
    assert (result.status, sent, len(waits)) == (529, 4, 3)


def test_retry_after(monkeypatch):
    _, _, waits = run(monkeypatch, reply(429, retry_after="7"), reply(200))
    assert waits == [7]
    _, sent, _ = run(monkeypatch, reply(429, retry_after="600"), reply(200))
    assert sent == 1


def test_wait_time():
    waits = [call.wait_time(5, 2) for _ in range(200)]
    assert min(waits) >= 2 and max(waits) <= 10


def test_pace():
    async def main():
        pace, loop = Pace(50), asyncio.get_running_loop()
        start = loop.time()
        await asyncio.gather(*(pace.wait() for _ in range(6)))
        return loop.time() - start

    assert asyncio.run(main()) >= 0.09
