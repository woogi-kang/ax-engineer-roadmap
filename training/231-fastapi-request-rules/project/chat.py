import asyncio
import json

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError

from auth import get_user
from db import connect
from settings import settings

router = APIRouter(prefix="/chat", tags=["문의"])


def find_user(token):
    with connect() as conn:
        return get_user(token, conn)


async def pass_on(channel, socket):
    try:
        async for message in channel.listen():
            if message["type"] == "message":
                await socket.send_text(message["data"])
    except RedisError:
        await socket.close(1011, "잠시 뒤에 다시 들어와 주세요")


@router.get("")
def show_chat():
    return FileResponse("chat.html")


@router.websocket("/{customer_id}")
async def talk(socket: WebSocket, customer_id: int):
    await socket.accept()
    try:
        user = await asyncio.to_thread(find_user, await socket.receive_text())
    except HTTPException as error:
        await socket.close(1008, error.detail)
        return
    except WebSocketDisconnect:
        return
    if not user["is_admin"] and user["id"] != customer_id:
        await socket.close(1008, "내 대화방이 아니에요")
        return
    room = f"chat:{customer_id}"
    async with Redis.from_url(settings.redis_url, decode_responses=True) as store:
        async with store.pubsub() as channel:
            await channel.subscribe(room)
            hearing = asyncio.create_task(pass_on(channel, socket))
            try:
                while True:
                    text = await socket.receive_text()
                    message = {"name": user["name"], "text": text}
                    await store.publish(room, json.dumps(message, ensure_ascii=False))
            except WebSocketDisconnect:
                pass
            finally:
                hearing.cancel()
