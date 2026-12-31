"""SDK와 내 코드가 모두 다시 보내면 요청이 몇 번 가는지 세어요. 서버 대신 늘 529로 답하는 가짜 응답을 써요."""

import asyncio

import httpx2

import call
from ask import make_payload

count = 0


def busy(request):
    global count
    count += 1
    return httpx2.Response(529)


class SdkLike:
    """공식 SDK의 기본값처럼, 실패하면 안에서 두 번 더 보내요."""

    def __init__(self, client):
        self.client = client

    async def post(self, *args, **options):
        for _ in range(3):
            response = await self.client.post(*args, **options)
        return response


async def main():
    call.wait_time = lambda n, after=0: 0
    async with httpx2.AsyncClient(base_url="http://model", transport=httpx2.MockTransport(busy)) as client:
        try:
            await call.send(SdkLike(client), make_payload("필통 샀어요."))
        except call.CallFailed as error:
            print(f"리뷰 1건에 요청 {count}번, 마지막 상태 {error.status}")


asyncio.run(main())
