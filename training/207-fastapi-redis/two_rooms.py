"""손님은 8000번, 사장님은 8001번 서버로 같은 대화방에 들어가요. 코드는 읽지 않아도 돼요.

쓰기: uv run two_rooms.py $GUEST $BOSS       로그인하고 받은 토큰 두 개
"""

import asyncio
import json
import sys
import urllib.request

import websockets

guest, boss = sys.argv[1:3]


def my_room():
    headers = {"Authorization": "Bearer " + guest}
    request = urllib.request.Request("http://127.0.0.1:8000/users/me", headers=headers)
    return json.loads(urllib.request.urlopen(request).read())["id"]


async def hear(name, socket):
    try:
        message = json.loads(await asyncio.wait_for(socket.recv(), 2))
        print(f"{name} 들은 말 | {message['name']}: {message['text']}")
    except TimeoutError:
        print(f"{name} 들은 말 | 없음. 2초를 기다렸어요")


async def main():
    room = my_room()
    async with websockets.connect(f"ws://127.0.0.1:8000/chat/{room}") as mine:
        async with websockets.connect(f"ws://127.0.0.1:8001/chat/{room}") as shop:
            await mine.send(guest)
            await shop.send(boss)
            await asyncio.sleep(1)
            await mine.send("지금 가도 돼요?")
            await hear("8000번 손님이", mine)
            await hear("8001번 사장님이", shop)


asyncio.run(main())
