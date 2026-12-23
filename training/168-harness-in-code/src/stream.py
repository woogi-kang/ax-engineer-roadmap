import asyncio


async def messages():
    for text in ["도구를 불러요", "결과를 받았어요", "답이에요"]:
        await asyncio.sleep(1)  # 에이전트가 일하는 시간을 1초로 흉내 내요
        yield text


async def main() -> None:
    async for text in messages():
        print(text)


asyncio.run(main())
