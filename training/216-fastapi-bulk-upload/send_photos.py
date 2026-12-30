"""연습용 사진 여러 장을 보내고 시간을 재요. 코드는 읽지 않아도 돼요.

쓰기: BOSS=$BOSS uv run send_photos.py all 20              한 요청에 스무 장
      BOSS=$BOSS uv run send_photos.py 4 20                한 장씩, 한꺼번에 네 장까지
      BOSS=$BOSS uv run send_photos.py 4 10 samples/note.png   이상한 파일 하나 섞기
내 컴퓨터에서 켠 서버에만 써요. 먼저 uv run make_photos.py 20으로 사진을 만들어요.
"""

import asyncio
import os
import sys
import time
from pathlib import Path

import httpx2

way, count, more = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
paths = [*sorted(Path("samples").glob("product*.jpg"))[:count], *map(Path, more)]
URL = "/products/1/photos"


async def send_one(client, path, turns):
    async with turns:
        return await client.post(URL, files={"file": (path.name, path.read_bytes(), "image/jpeg")})


async def main():
    headers = {"Authorization": f"Bearer {os.environ['BOSS']}"}
    async with httpx2.AsyncClient(
        base_url="http://127.0.0.1:8000", headers=headers, timeout=120
    ) as client:
        old = {photo["id"] for photo in (await client.get(URL)).json()}
        start = time.perf_counter()
        if way == "all":
            files = [("files", (path.name, path.read_bytes(), "image/jpeg")) for path in paths]
            res = await client.post(URL + "/all", files=files)
            print(res.status_code, res.text)
        else:
            turns = asyncio.Semaphore(int(way))
            answers = await asyncio.gather(*[send_one(client, path, turns) for path in paths])
            for path, res in zip(paths, answers):
                if res.is_error:
                    print(f"{path.name}  {res.status_code}  {res.json()['detail']}")
            print(f"{len(paths)}장 가운데 {sum(res.is_success for res in answers)}장을 받아 줬어요")
        print(f"기다린 시간      {time.perf_counter() - start:.1f}초")
        if way == "all" and res.is_error:
            return
        while True:
            new = [photo for photo in (await client.get(URL)).json() if photo["id"] not in old]
            if all(photo.get("status") != "줄이는 중" for photo in new):
                break
            await asyncio.sleep(0.1)
        done = sum(photo.get("status", "완료") == "완료" for photo in new)
        print(f"모두 준비되기까지 {time.perf_counter() - start:.1f}초, 볼 수 있는 사진 {done}장")


asyncio.run(main())
